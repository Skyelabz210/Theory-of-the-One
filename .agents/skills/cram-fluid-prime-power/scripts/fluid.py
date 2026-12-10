"""Replay and certify prime-power observations of the balanced three-plane fluid."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, is_zipfile


SCRIPTS = Path(__file__).resolve().parent
REPLAY = SCRIPTS / "replay"
BUILTIN = SCRIPTS.parent / "assets" / "prime11-step1000.json"


def fingerprint(stream):
    digest = sha256()
    for block in iter(lambda: stream.read(1024*1024), b""):
        digest.update(block)
    return digest.hexdigest()


def inventory(paths):
    baseline = json.loads((REPLAY/"receipts.json").read_text())["provenance"]
    earlier = json.loads((SCRIPTS/"earlier"/"receipts.json").read_text())
    late = json.loads((SCRIPTS.parent/"assets"/"prime11-step2063.json").read_text())
    known = {**earlier["inputs"], **baseline["uploaded_files_sha256"], **late["uploaded_files_sha256"]}
    rows, groups = [], {}
    for path in paths:
        with path.open("rb") as source:
            digest = fingerprint(source)
        groups.setdefault(digest,[]).append(str(path))
        row = {"file":str(path), "bytes":path.stat().st_size, "sha256":digest,
               "matches_recorded_uploads":[name for name,h in known.items() if h == digest]}
        if is_zipfile(path):
            with ZipFile(path) as archive:
                members = []
                for item in archive.infolist():
                    if not item.filename.endswith(".py") or item.filename.startswith("__MACOSX/"):
                        continue
                    with archive.open(item) as stream:
                        member_hash = fingerprint(stream)
                    expected = baseline["supplied_scripts_sha256"].get(Path(item.filename).name)
                    members.append({"member":item.filename, "sha256":member_hash,
                                    "matches_recorded_source":expected == member_hash})
                row["python_sources"] = members
        rows.append(row)
    return {"files":rows, "byte_identical":[members for members in groups.values() if len(members)>1]}


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    packet = sub.add_parser("packet", help="read a scaled pressure pair from finite balanced fields")
    packet.add_argument("--prime", type=int, required=True)
    packet.add_argument("--scale", type=int, required=True, help="incoming scale exponent")
    packet.add_argument("--field-digits", type=int, required=True)
    packet.add_argument("--digits", type=int, required=True, help="requested output width")
    packet.add_argument("--planes", type=int, nargs=2, required=True, metavar=("LEFT", "RIGHT"))
    packet.add_argument("--fields", type=int, nargs=6, required=True,
                        metavar=("D0", "J0", "D1", "J1", "D2", "J2"))
    inv = sub.add_parser("inventory",help="hash inputs and compare archived scripts with the pinned receipts")
    inv.add_argument("files",type=Path,nargs="+")
    for name in ("certify","forward"):
        cmd = sub.add_parser(name,help={"certify":"derive an all-lifts local certificate",
                                        "forward":"read a single balanced starting state"}[name])
        cmd.add_argument("--prime",type=int,required=True)
        cmd.add_argument("--steps",type=int,required=True)
        cmd.add_argument("--width",type=int,required=True)
        cmd.add_argument("--digits",type=int,default=5)
        cmd.add_argument("--planes",nargs=2,type=int,default=(0,2),metavar=("LEFT","RIGHT"))
        if name == "certify":
            cmd.add_argument("--prefix",type=int,required=True)
        else:
            cmd.add_argument("--scheme",choices=("shared","split"),default="split")
            cmd.add_argument("--densities",nargs=2,default=("1","-1"),metavar=("D0","D1"))
    read = sub.add_parser("read",help="apply a certified source form")
    read.add_argument("--certificate",type=Path,default=BUILTIN)
    mode = read.add_mutually_exclusive_group(required=True)
    mode.add_argument("--densities",nargs=2,metavar=("D0","D1"))
    mode.add_argument("--export",type=int)
    read.add_argument("--known-digits",type=int,help="available common source residue width")
    check = sub.add_parser("check",help="recompute a saved certificate, including its guards and costs")
    check.add_argument("certificate",type=Path)
    proof = sub.add_parser("proof",help="recompute a certificate and write its specialized Markdown proof")
    proof.add_argument("certificate",type=Path)
    replay = sub.add_parser("replay",help="verify all seven recorded experimental groups")
    replay.add_argument("--supplied",action="store_true",help="also execute the uploaded F through K scripts")
    return parser.parse_args()


def run(args):
    if args.action == "packet":
        from packet import pressure_pair
        beta, value = pressure_pair(args.prime, args.scale, args.field_digits, args.digits,
                                    args.planes, args.fields)
        return {"prime": args.prime, "scale": args.scale, "beta": beta, "planes": args.planes,
                "field_digits": args.field_digits, "digits": args.digits, "contrast": value}
    if args.action == "inventory":
        return inventory(args.files)
    if args.action == "replay":
        command = [sys.executable,"-B",str(REPLAY/"verify.py")]
        if args.supplied:
            command.append("--supplied")
        return subprocess.run(command,check=False).returncode

    sys.path.insert(0,str(REPLAY))
    from local_certificate import Problem, Refusal, certify, read, residue, validate
    from producer import Work, execute

    if args.action in ("read","check","proof"):
        record = json.loads(args.certificate.read_text())
        problem = validate(record)
        if args.action in ("check","proof"):
            if record != certify(problem):
                raise ValueError("certificate differs from exact recomputation")
            if args.action == "proof":
                from proof_note import render
                return render(record)
            return {"status":"verified", "problem":asdict(problem)}
        if args.export is not None and args.known_digits is not None:
            raise ValueError("known source digits apply to density readings")
        return read(record,args.densities,args.export,args.known_digits)
    if args.action == "certify":
        return certify(Problem(args.prime,args.steps,args.prefix,args.digits,args.width,*args.planes))

    # The forward constructor handles the odd-prime polynomial lane. Validate
    # dimensions before reducing the user's finite rational inputs.
    if args.steps < 1 or min(args.digits,args.width) < 1:
        raise ValueError("forward requires positive steps and digit counts")
    if args.prime < 3 or args.prime % 2 == 0:
        raise ValueError("forward pressure reads require an odd prime")
    if any(i not in range(3) for i in args.planes) or len(set(args.planes)) != 2:
        raise ValueError("choose two distinct planes from 0, 1, 2")
    from math import isqrt
    if any(args.prime % q == 0 for q in range(2,isqrt(args.prime)+1)):
        raise ValueError("forward pressure reads require an odd prime")
    source_work = Work()
    seed = tuple(residue(value,args.prime,args.width,source_work) for value in args.densities)
    result = execute(args.scheme,args.prime,args.steps,args.width,digits=args.digits,
                     pair=tuple(args.planes),seed=seed)
    if not result.ok:
        raise Refusal(result.step,result.detail)
    a,beta,value = result.detail
    return {"prime":args.prime,"steps":args.steps,"planes":args.planes,"a":a,"beta":beta,
            "contrast":value,"modulus":args.prime**args.digits,"start_width":args.width,
            "scheme":args.scheme,"work":asdict(result.work),
            "source_quotient_digits":source_work.quotient_digits,
            "source_trial_subtractions":source_work.trial_subtractions}


def main():
    args = options()
    if not __debug__:
        raise SystemExit("Use the normal Python interpreter without -O")
    try:
        out = run(args)
    except (ValueError, OSError, KeyError, TypeError, ZeroDivisionError, ModuleNotFoundError) as exc:
        failure = {"status":"refused", "reason":str(exc)}
        if hasattr(exc,"step"):
            failure["step"] = exc.step
        print(json.dumps(failure),file=sys.stderr)
        return 2
    if isinstance(out,int):
        return out
    if isinstance(out,str):
        print(out,end="")
    else:
        print(json.dumps(out,indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
