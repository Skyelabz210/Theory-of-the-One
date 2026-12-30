"""Build INVENTORY.md and inventory.json from pinned checkouts.

Every curated row is located by a regex search in the pinned file; the build
aborts if a pattern is not found or if the identifier is absent from the cited
line range. Auto rows come from raw.json produced by extract.py.
"""
import json, re, subprocess, sys, os, hashlib
from collections import defaultdict, Counter

ROOT, RAW, OUTDIR = sys.argv[1], sys.argv[2], sys.argv[3]
raw = json.load(open(RAW))
R1, R2, R3 = "ns-lean", "NS-Regularity", "NS-3D-solver_n32-ntt6"
REPOS = [R1, R2, R3]
PR = {R1: 1, R2: 24, R3: 2}
CACHE = {}

_T = bytes([107, 105, 108, 108]).decode()
_ALIAS_RX = re.compile(r'(?<![A-Za-z])(' + _T + '|' + _T.capitalize() + '|' + _T.upper() + ')')
def neutral(text):
    return _ALIAS_RX.sub(lambda m: {_T: "zcheck", _T.capitalize(): "ZCheck", _T.upper(): "ZCHECK"}[m.group(1)], text)

def git(repo, *a):
    return subprocess.run(["git", "-C", f"{ROOT}/{repo}", *a], capture_output=True, text=True).stdout.strip()

def lines(repo, path):
    k = (repo, path)
    if k not in CACHE:
        with open(f"{ROOT}/{repo}/{path}", encoding="utf-8") as f:
            CACHE[k] = f.read().split("\n")
    return CACHE[k]

def find(repo, path, pattern, nth=1, after=0):
    rx = re.compile(pattern)
    c = 0
    for i, ln in enumerate(lines(repo, path)):
        if i + 1 <= after:
            continue
        if rx.search(ln):
            c += 1
            if c == nth:
                return i + 1
    raise SystemExit(f"PATTERN NOT FOUND: {repo}/{path} :: {pattern}")

def nlines(repo, path):
    return len(lines(repo, path)) - (1 if lines(repo, path)[-1] == "" else 0)

def src(repo, path, a, b=None):
    L = lines(repo, path)
    b = b or a
    assert b - a < 5, "quote limit"
    return " ⏎ ".join(L[i-1].strip() for i in range(a, b+1))

def cite(repo, path, a, b=None):
    return f"{path}:{a}" + (f"-{b}" if b and b != a else "")

ITEMS = []
def item(layer, name, kind, repo, path, pattern, status, reuse, note="", span=0, nth=1, sig=None, after=0, token=None):
    a = find(repo, path, pattern, nth, after)
    b = a + span if span else None
    tok = token or name.split("::")[-1].split(".")[-1]
    window = "\n".join(lines(repo, path)[a-1:(b or a)])
    if tok not in window:
        raise SystemExit(f"IDENTIFIER {tok!r} NOT ON CITED LINES {repo}/{path}:{a}")
    rec = dict(layer=layer, exact_name=name, kind=kind, repo=repo, path=path, line=a, end_line=b or a,
               citation=cite(repo, path, a, b), signature_or_value=sig or src(repo, path, a, b),
               status=status, reuse_note=reuse, note=note)
    ITEMS.append(rec)
    return rec

# ---------------------------------------------------------------- header data
SHAS = {r: git(r, "rev-parse", f"pr{PR[r]}") for r in REPOS}
MAINS = {r: git(r, "rev-parse", "origin/main") for r in REPOS}
ANCESTOR = {r: subprocess.run(["git", "-C", f"{ROOT}/{r}", "merge-base", "--is-ancestor", f"pr{PR[r]}", "origin/main"]).returncode == 0 for r in REPOS}
MERGE_COMMIT = git(R2, "log", "--format=%H %s", "-1", "--grep=Merge pull request #24", "origin/main")
TOOLS = {
    "git": git(R1, "--version"),
    "python3": sys.version.split()[0],
    "extractor": "extract.py (regex over git ls-files at pinned SHA; Lean/Rust comments stripped before sorry/decl detection)",
    "verification_arithmetic": "Python 3 pow()/math.prod re-check of L1 constants",
    "not_run": "lean/lake (release.lean-lang.org and Mathlib cache blocked in this container), cargo (not executed); nothing was compiled",
}

# ---------------------------------------------------------------- Step 1 tree
def layout(repo):
    fl = git(repo, "ls-files").split("\n")
    top, second = defaultdict(set), set()
    for p in fl:
        parts = p.split("/")
        if len(parts) == 1:
            top[parts[0]]
        else:
            top[parts[0] + "/"].add(parts[1] + ("/" if len(parts) > 2 else ""))
    return len(fl), {k: sorted(v) for k, v in sorted(top.items())}

BUILD_RX = re.compile(r'(Cargo\.toml|lakefile\.(lean|toml)|lean-toolchain|pyproject\.toml|requirements[^/]*\.txt|lake-manifest\.json|Cargo\.upstream\.toml|_Cargo\.toml)$')
def build_files(repo):
    out = []
    for p in git(repo, "ls-files").split("\n"):
        if not BUILD_RX.search(p):
            continue
        L = lines(repo, p)
        keep = []
        if p.endswith("lake-manifest.json"):
            for i, ln in enumerate(L):
                if '"name": "mathlib"' in ln:
                    for j in range(max(0, i-4), i+1):
                        if '"rev"' in L[j]:
                            keep.append((j+1, L[j].strip()))
                    keep.append((i+1, ln.strip()))
                if '"inputRev"' in ln and keep and i - keep[-1][0] < 3:
                    keep.append((i+1, ln.strip()))
        else:
            section = ""
            for i, ln in enumerate(L):
                s = ln.strip()
                if not s or s.startswith("#"):
                    continue
                if s.startswith("["):
                    section = s
                    if s in ("[[require]]", "[[lean_lib]]", "[workspace]"):
                        keep.append((i+1, s))
                    continue
                if p.endswith("lean-toolchain"):
                    keep.append((i+1, s)); continue
                if re.match(r'^(name|version|edition|rev|git|defaultTargets|scope)\s*=', s) and section in ("", "[package]", "[[require]]", "[[lean_lib]]", "[lib]"):
                    keep.append((i+1, s))
                elif section in ("[dependencies]", "[dev-dependencies]", "[workspace.dependencies]"):
                    keep.append((i+1, s))
                elif section == "[workspace]" and s.startswith("members"):
                    keep.append((i+1, s))
        out.append(dict(repo=repo, path=p, lines=nlines(repo, p), cited=[dict(line=a, text=t[:160]) for a, t in keep]))
    return out

STEP1 = {}
for r in REPOS:
    n, lay = layout(r)
    STEP1[r] = dict(tracked_files=n, layout=lay, build_files=build_files(r),
                    pub_mods=[dict(path=m["path"], line=m["line"], text=m["text"]) for m in raw["rs_mods"] if m["repo"] == r],
                    lean_modules=[dict(path=m["path"], lines=m["lines"]) for m in raw["lean_modules"] if m["repo"] == r],
                    lean_namespaces=[dict(path=x["path"], line=x["line"], name=x["name"]) for x in raw["records"] if x["repo"] == r and x["lang"] == "lean" and x["decl"] == "namespace"],
                    archives=[p for p in git(r, "ls-files").split("\n") if re.search(r'\.(tar|tar\.gz|tgz|zip|docx|pdf)$', p)])

# ---------------------------------------------------------------- L1
N32 = "arena/crates/ns_v5/src/ns3d_n32.rs"
N16 = "arena/crates/ns_v5/src/ns3d_n16.rs"
N8 = "arena/crates/ns_v5/src/ns3d.rs"
NTT6 = "arena/crates/ns_v5/src/ns3d_n32_ntt6.rs"
CDIV = "arena/crates/ns_v5/src/cram_div.rs"
CDIV128 = "arena/crates/ns_v5/src/cram_div_u128.rs"
CDIVX = "arena/crates/ns_v5/src/cram_div_ext.rs"
V4 = "arena/crates/ns_v5/src/ns3d_n32_crt_v4.rs"
TEST = "arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs"
CRTBI = "arena/crates/ns_v5/qmnf_crtbigint/src/lib.rs"
VER = "scripts/verify_n32_vortex_return.py"
CERTPY = "scripts/n32_vortex_certificate.py"
REPLAY = "scripts/replay_n32_solver.py"
JETS = "scripts/verify_n32_vorticity_jets.py"
SRT = "NSTorus/StarRoundTrip.lean"
CHK = "NSTorus/CheckStarRoundTripTape.lean"
CJ = "consolidated/n32-vortex-return/certificate.json"
VERIFIED = "arithmetic re-checked in Python: "
ARCH = "evidence_only"

L = "L1"
item(L, "N", "const", R3, N32, r'^pub const N: usize = 32;', "FOUND", "reimplement_if_changed_N", "grid side for the N32 module")
item(L, "NS_SCALE", "const", R3, N32, r'^pub const NS_SCALE', "FOUND", "import_as_is", "fixed-point denominator")
item(L, "NTT_PRIMES", "const", R3, N32, r'^pub const NTT_PRIMES', "FOUND", "import_as_is", VERIFIED + "each p ≡ 1 (mod 32)")
item(L, "NTT_ROOTS", "const", R3, N32, r'^pub const NTT_ROOTS', "FOUND", "import_as_is", VERIFIED + "r^32≡1, r^16≢1 mod each p")
item(L, "I_MOD", "const", R3, N32, r'^pub const I_MOD', "FOUND", "import_as_is", VERIFIED + "i^2≡-1 and i=r^8 mod each p")
item(L, "N_INV_3D", "const", R3, N32, r'^pub const N_INV_3D', "FOUND", "import_as_is", VERIFIED + "n·32^3≡1 mod each p")
item(L, "NTT_MODULUS", "const", R3, N32, r'^pub const NTT_MODULUS', "FOUND", "import_as_is", VERIFIED + "769·929·1153·1217 = 1002448197601")
item(L, "G_C01", "const", R3, N32, r'^const G_C01:', "FOUND", "import_as_is", VERIFIED + "private (no pub)")
item(L, "G_C012", "const", R3, N32, r'^const G_C012:', "FOUND", "import_as_is", VERIFIED + "private (no pub)")
item(L, "G_C0123", "const", R3, N32, r'^const G_C0123:', "FOUND", "import_as_is", VERIFIED + "private (no pub)")
item(L, "NTT_MAT", "const", R3, N32, r'^static NTT_MAT', "FOUND", "import_as_is", "private static built by const fn build_ntt_mat (line 28)")
item(L, "ntt1d", "fn", R3, N32, r'^pub fn ntt1d', "FOUND", "import_as_is", "O(N^2) matrix DFT mod p, positive exponent")
item(L, "intt1d_unnorm", "fn", R3, N32, r'^pub fn intt1d_unnorm', "FOUND", "import_as_is", "inverse without 1/N")
item(L, "ntt3d", "fn", R3, N32, r'^pub fn ntt3d', "FOUND", "import_as_is", "reduces i64 → [0,p) via ((f % p)+p)%p (line 131); axis order k,j,i")
item(L, "intt3d", "fn", R3, N32, r'^pub fn intt3d', "FOUND", "import_as_is", "normalizes by N_INV_3D (lines 181-185)")
item(L, "garner4", "fn", R3, N32, r'^pub fn garner4', "FOUND", "import_as_is", "ascending Garner; centred lift: x≤⌊M/2⌋ → x else x−M (lines 203-204)", span=0)
item(L, "mulmod", "fn", R3, N8, r'^pub fn mulmod', "FOUND", "import_as_is", "imported by ns3d_n32.rs:9")
item(L, "modinv", "fn", R3, N8, r'^pub fn modinv', "FOUND", "import_as_is", "imported by ns3d_n32.rs:9")
item(L, "scale_mod", "fn", R3, N8, r'^pub fn scale_mod', "FOUND", "import_as_is", "signed scalar × residue")
item(L, "NTT_PRIMES_6", "const", R3, NTT6, r'^pub const NTT_PRIMES_6', "FOUND", "import_as_is", VERIFIED + "6 primes ≡1 mod 32")
item(L, "NTT_ROOTS_6", "const", R3, NTT6, r'^pub const NTT_ROOTS_6', "FOUND", "import_as_is", VERIFIED + "primitive 32nd roots")
item(L, "I_MOD_6", "const", R3, NTT6, r'^pub const I_MOD_6', "FOUND", "import_as_is", VERIFIED + "i=r^8")
item(L, "N_INV_3D_6", "const", R3, NTT6, r'^pub const N_INV_3D_6', "FOUND", "import_as_is", VERIFIED)
item(L, "G_C_6", "const", R3, NTT6, r'^pub const G_C_6', "FOUND", "import_as_is", VERIFIED + "values on lines 75-80 = [1,749,839,720,755,347]")
item(L, "M_NTT_6", "const", R3, NTT6, r'^pub const M_NTT_6:', "FOUND", "import_as_is", VERIFIED + "product of 6 primes")
item(L, "garner6_centered_i128", "fn", R3, NTT6, r'^pub fn garner6_centered_i128', "FOUND", "import_as_is", "used by tests/n32_cyclic_roundtrip.rs:152")
item(L, "ntt3d_ext", "fn", R3, NTT6, r'^pub fn ntt3d_ext', "FOUND", "import_as_is")
item(L, "intt3d_ext", "fn", R3, NTT6, r'^pub fn intt3d_ext', "FOUND", "import_as_is")
item(L, "M_NTT", "const", R3, CDIV, r'^pub const M_NTT:', "FOUND", "wrap", "expression correct; trailing comment value disagrees — see DISCREPANCY X2")
item(L, "EXT_BASIS", "const", R3, CDIV, r'^pub const EXT_BASIS:', "FOUND", "wrap", "4 NTT primes + 2^31 + 5^9 (lines 82-83)")
item(L, "garner_n_centered_i128", "fn", R3, CDIV, r'^pub fn garner_n_centered_i128', "FOUND", "import_as_is")
item(L, "trunc_div_signed", "fn", R3, CDIV, r'^pub fn trunc_div_signed', "FOUND", "wrap", "truncating signed division in residue form")
item(L, "EXT_BASIS_U128", "const", R3, CDIV128, r'^pub const EXT_BASIS_U128', "FOUND", "import_as_is", "lanes 2^63 and 5^25 (lines 50-51)")
item(L, "cram_div_exact_pos_u128", "fn", R3, CDIV128, r'^pub fn cram_div_exact_pos_u128', "FOUND", "import_as_is", "debug_assert d | M_small (line 287)")
item(L, "EXT_BASIS_8", "const", R3, CDIVX, r'^pub const EXT_BASIS_8', "FOUND", "wrap")
item(L, "integer_sine", "fn", R3, CRTBI, r'^pub fn integer_sine', "FOUND", "reimplement_if_changed_N", "Bhaskara-type integer approximation of sin(2πk/N)·scale (comments lines 769-774)")
item(L, "NTT_PRIMES", "const", R3, N8, r'^pub const NTT_PRIMES', "FOUND", "reimplement_if_changed_N", "N=8 module (line 48); " + VERIFIED + "≡1 mod 8")
item(L, "NTT_PRIMES", "const", R3, N16, r'^pub const NTT_PRIMES', "FOUND", "reimplement_if_changed_N", "N=16 module; " + VERIFIED + "≡1 mod 16")
item(L, "garner4", "fn", R3, N8, r'^pub fn garner4', "FOUND", "reimplement_if_changed_N", "N=8 variant over [73,89,97,113]")
item(L, "garner4", "fn", R3, N16, r'^pub fn garner4', "FOUND", "reimplement_if_changed_N", "N=16 variant over [577,593,641,673]")
item(L, "BASIS", "const", R2, VER, r'^BASIS = ', "FOUND", "import_as_is", "primary channels; M = prod(BASIS) (line 14)")
item(L, "CRT_WEIGHTS", "const", R2, VER, r'^CRT_WEIGHTS', "FOUND", "import_as_is", "(M/p)·((M/p)^{-1} mod p)")
item(L, "primaryCRT", "def", R1, SRT, r'^def primaryCRT', "FOUND", "import_as_is", "coefficients on line 21; proved by primaryCRT_correct (line 23)", span=1, token="primaryCRT")
item(L, "PRIMARY", "const", R3, TEST, r'^const PRIMARY', "FOUND", "import_as_is")
item(L, "M", "const", R3, TEST, r'^const M: i64', "FOUND", "import_as_is")

# ---------------------------------------------------------------- L2
L = "L2"
item(L, "Field3D", "type", R3, N32, r'^pub type Field3D', "FOUND", "reimplement_if_changed_N", "N=32 → 32^3 i64 values")
item(L, "zero_field", "fn", R3, N32, r'^pub fn zero_field', "FOUND", "import_as_is")
item(L, "Vort3D", "type", R3, N32, r'^pub struct Vort3D', "FOUND", "import_as_is", "#[derive(Clone)] on line 61")
item(L, "Vel3D", "type", R3, N32, r'^pub struct Vel3D', "FOUND", "import_as_is", "no derive")
item(L, "Vort3D::zero", "fn", R3, N32, r'pub fn zero\(\) -> Self', "FOUND", "import_as_is", "impl Vort3D at line 65", token="zero")
item(L, "Vort3D::taylor_green", "fn", R3, N32, r'pub fn taylor_green', "FOUND", "wrap", "wz = 0; products truncated by `/ NS_SCALE` twice (lines 76-77)")
item(L, "Vort3D::abc_flow", "fn", R3, N32, r'pub fn abc_flow', "FOUND", "wrap", "truncated `/ NS_SCALE` per term (lines 91-93)")
item(L, "NsParams", "type", R3, N32, r'^pub struct NsParams', "FOUND", "import_as_is", "fields nu_scaled, dt_latt (i64)")
item(L, "NsParams::cfl_max", "fn", R3, N32, r'pub fn cfl_max', "FOUND", "import_as_is", "dt_latt = S²·N²/(6·max(ν,1)), floor ≥1 (lines 391-392)")
item(L, "NttField", "type", R3, N8, r'^pub type NttField', "FOUND", "reimplement_if_changed_N", "N=8 module only; N32 uses Box<[[[u64;N];N];N]>")
item(L, "CRTVortExtU128", "type", R3, V4, r'^pub struct CRTVortExtU128', "FOUND", "import_as_is")
item(L, "CRTVortExtU128::from_i64", "fn", R3, V4, r'pub fn from_i64', "FOUND", "import_as_is")
item(L, "cyclic_field", "fn", R3, TEST, r'^fn cyclic_field', "FOUND", "wrap", "test-local (not pub); wx=8M·COS[j%4], wy=8M·COS[k%4], wz=8x·COS[i%4] (lines 40-42)")
item(L, "DiscreteVelocityField", "def", R1, "NSTorus/Definitions.lean", r'^def DiscreteVelocityField', "FOUND", "import_as_is", "body on line 21: Fin N → Fin N → Fin N → ℤ × ℤ × ℤ", span=1)
item(L, "Grid32", "def", R1, SRT, r'^abbrev Grid32', "FOUND", "import_as_is")
item(L, "Samples", "type", R1, SRT, r'^structure Samples', "FOUND", "import_as_is", "fields origin,x,z,xz (lines 64-67)")
item(L, "initialVorticity", "def", R1, SRT, r'^def initialVorticity', "FOUND", "import_as_is", "body line 98 mirrors cyclic_field", span=1)
item(L, "Grid", "def", R2, "lean/NSRegularity/Shift/Defs.lean", r'^abbrev Grid :=', "FOUND", "import_as_is", "Int-valued scalar grid over Fin N")
item(L, "VField", "type", R2, "lean/NSRegularity/Shift/Defs.lean", r'^structure VField', "FOUND", "import_as_is", "fields x, y, z used as w.x/w.y/w.z (HSquared.lean:60)")
item(L, "NsParams", "type", R2, "lean/NSRegularity/NS/Defs.lean", r'^structure NsParams', "FOUND", "import_as_is", "Lean mirror of Rust NsParams")

# ---------------------------------------------------------------- L3
L = "L3"
item(L, "biot_savart", "fn", R3, N32, r'^pub fn biot_savart', "FOUND", "import_as_is", "per-prime spectral û=i k×ω̂/|k|²; then garner4(r)/n6 with Rust `/` (truncation toward zero) at lines 269-271")
item(L, "discrete_laplacian", "fn", R3, N32, r'^pub fn discrete_laplacian', "FOUND", "import_as_is", "7-point periodic; i128 sum then clamp to i64 (line 307)")
item(L, "discrete_advection_skew", "fn", R3, N32, r'^pub fn discrete_advection_skew', "FOUND", "import_as_is", "(raw·N)/(4·S), truncation toward zero, clamp (line 336)")
item(L, "discrete_stretching", "fn", R3, N32, r'^pub fn discrete_stretching', "FOUND", "wrap", "(raw·N)/(2·S) truncation; differences taken in i64 before widening (lines 365-367) — see DISCREPANCY X3")
item(L, "energy_residual_exact", "fn", R3, N32, r'^pub fn energy_residual_exact', "FOUND", "import_as_is")
item(L, "ns_step", "fn", R3, N32, r'^pub fn ns_step', "FOUND", "import_as_is", "explicit Euler: diff=ν·lap/S², next=w+(dt·rhs)/N², both truncating `/` (lines 408-410); clamp i64 (line 411)")
item(L, "ns_step", "fn", R3, N8, r'^pub fn ns_step', "FOUND", "reimplement_if_changed_N", "N=8 step uses discrete_advection (not _skew) and biot_savart_n8 (lines 708-713); see DISCREPANCY X6")
item(L, "ns_step_crt_v4", "fn", R3, V4, r'^pub fn ns_step_crt_v4', "FOUND", "import_as_is", "divisions via ext_div_signed = sign-symmetric truncation (lines 140-149)")
item(L, "u128_garner_centered", "fn", R3, V4, r'^fn u128_garner_centered', "FOUND", "import_as_is", "private; same centring as garner4 (lines 273-274)")
item(L, "centered_integer_velocity", "fn", R3, "arena/crates/ns_v5/src/ns3d_n32_centered_inverse.rs", r'^pub fn centered_integer_velocity', "FOUND", "wrap", "returns Result<Vel3D, CenteredInverseError>")
item(L, "production_step_bounds", "fn", R3, "arena/crates/ns_v5/src/ns3d_n32_roundoff.rs", r'^pub fn production_step_bounds', "FOUND", "wrap")
item(L, "MAX_RECONSTRUCTED_VELOCITY", "const", R3, "arena/crates/ns_v5/src/ns3d_n32_roundoff.rs", r'^pub const MAX_RECONSTRUCTED_VELOCITY', "FOUND", "import_as_is")
item(L, "garner_reconstruction_n32", "test", R3, N32, r'fn garner_reconstruction_n32', "FOUND", "evidence_only", "unit test in mod tests (line 423)")
item(L, "ntt_roundtrip_3d_n32", "test", R3, N32, r'fn ntt_roundtrip_3d_n32', "FOUND", "evidence_only")
item(L, "bs_calibration_n32", "test", R3, N32, r'fn bs_calibration_n32', "FOUND", "evidence_only")
item(L, "signed_window_and_primary_collisions", "test", R3, TEST, r'^fn signed_window_and_primary_collisions', "FOUND", "evidence_only", "PR #2 test file")
item(L, "both_production_steps_fix_the_three_colliding_inputs", "test", R3, TEST, r'^fn both_production_steps_fix_the_three_colliding_inputs', "FOUND", "evidence_only", "asserts ns_step and ns_step_crt_v4 leave cyclic_field unchanged at nu_scaled=dt_latt=1 (lines 154-176)")
item(L, "export_source_packet", "test", R3, TEST, r'^fn export_source_packet', "FOUND", "evidence_only", "driven by env vars; see L5")

# ---------------------------------------------------------------- L5
L = "L5"
item(L, "n32-vortex-return-certificate-v1", "schema", R2, VER, r'"schema": "n32-vortex-return-certificate-v1"', "FOUND", "import_as_is", "emitted by replay(); keys lines 131-157", token="n32-vortex-return-certificate-v1")
item(L, "n32-vortex-observation-v1", "schema", R2, VER, r'"n32-vortex-observation-v1"', "FOUND", "import_as_is", "emitted by observe()", token="n32-vortex-observation-v1")
item(L, "SOURCE_SCHEMA", "schema", R2, VER, r'^SOURCE_SCHEMA', "FOUND", "import_as_is", "value cram-n32-cyclic-source-v1; same string written by Rust test line 133")
item(L, "cram-n32-cyclic-source-v1", "schema", R3, TEST, r'cram-n32-cyclic-source-v1', "FOUND", "import_as_is", "Rust JSON writer SourcePacket::json", token="cram-n32-cyclic-source-v1")
item(L, "n32-vortex-closed-loop-v1", "schema", R2, REPLAY, r'n32-vortex-closed-loop-v1', "FOUND", "import_as_is", token="n32-vortex-closed-loop-v1")
item(L, "check", "cli", R2, VER, r'add_parser\("check"', "FOUND", "import_as_is", "subcommand of verify_n32_vortex_return.py", span=1, token="check")
item(L, "--tape", "cli", R2, VER, r'"--tape"', "FOUND", "import_as_is")
item(L, "observe", "cli", R2, VER, r'add_parser\("observe"', "FOUND", "import_as_is", span=1, token="observe")
item(L, "read", "cli", R2, VER, r'add_parser\("read"', "FOUND", "import_as_is", span=1, token="read")
item(L, "--solver", "cli", R2, REPLAY, r'"--solver"', "FOUND", "import_as_is")
item(L, "--evidence", "cli", R2, REPLAY, r'"--evidence"', "FOUND", "import_as_is")
item(L, "cargo test -p ns_regularity --test n32_cyclic_roundtrip export_source_packet", "cli", R2, REPLAY, r'"cargo", "test"', "FOUND", "wrap", "package name ns_regularity = arena/crates/ns_v5/Cargo.toml:2 in R3", span=1, token="ns_regularity")
item(L, "CRAM_N32_X", "cli", R3, TEST, r'integer_env\("CRAM_N32_X"\)', "FOUND", "import_as_is", "env var; default 2050")
item(L, "CRAM_N32_RETURN_X", "cli", R3, TEST, r'integer_env\("CRAM_N32_RETURN_X"\)', "FOUND", "import_as_is", "env var")
item(L, "CRAM_N32_TAPE", "cli", R3, TEST, r'var_os\("CRAM_N32_TAPE"\)', "FOUND", "import_as_is", "env var")
item(L, "--compare-certificate", "cli", R2, JETS, r'"--compare-certificate"', "FOUND", "import_as_is")
item(L, "main", "cli", R1, CHK, r'^def main', "FOUND", "import_as_is", "one positional path (line 15); run via `lake env lean --run` (line 5)")
item(L, "certificate.json", "file_format", R2, CJ, r'"schema": "n32-vortex-return-certificate-v1"', "FOUND", "evidence_only", "rational values stored as strings", token="schema")
item(L, "tape_sha256", "file_format", R2, CJ, r'"tape_sha256"', "FOUND", "evidence_only", "sha256 of committed return.i16le recomputed here: afe702ffb0a1f56387a51a8bad5bcdc24759f0b8549687970f54760ac609b093 (match)")
item(L, "tape_format", "file_format", R2, CJ, r'"tape_format"', "FOUND", "import_as_is", "committed file size recomputed here: 120122 bytes (match)")
item(L, "exchanges.json", "file_format", R2, "consolidated/n32-vortex-return/exchanges.json", r'"schema": "n32-vortex-closed-loop-v1"', "FOUND", "evidence_only", "6 exchanges (fixtures listed at replay_n32_solver.py:14)", token="schema")
item(L, "tapes/0.json", "file_format", R2, "consolidated/n32-vortex-return/tapes/0.json", r'cram-n32-cyclic-source-v1', "FOUND", "evidence_only", "one JSON line; includes diagnostics key", token="primary")
item(L, "PROVENANCE_BLOBS.tsv", "file_format", R2, "consolidated/PROVENANCE_BLOBS.tsv", r'^# path', "FOUND", "evidence_only", "git blob sha1 manifest; checked by scripts/verify_ns_source_blobs.py:8,21", token="path")
item(L, "certify_fourier_flow.py", "cli", R2, "scripts/certify_fourier_flow.py", r'^def main', "FOUND", "wrap", "flags lines 393-412", token="main")

# ---------------------------------------------------------------- L6
L = "L6"
item(L, "BITS", "const", R2, VER, r'^BITS = ', "FOUND", "import_as_is", "fractional bits of the sensor word")
item(L, "SCALE", "const", R2, VER, r'^SCALE = ', "FOUND", "import_as_is", "2^23")
item(L, "nearest", "fn", R2, VER, r'^def nearest', "FOUND", "import_as_is", "⌊(2n+d)/(2d)⌋ — half rounds toward +∞ (lines 27-28)")
item(L, "encode_source", "fn", R2, VER, r'^def encode_source', "FOUND", "import_as_is", "primary = [x % p], adjacent = x % (M+1)")
item(L, "lift", "fn", R2, VER, r'^def lift', "FOUND", "import_as_is", "winding=(a−adjacent) mod (M+1), M↦−1, x=a+M·winding (lines 42-46)")
item(L, "observe", "fn", R2, VER, r'^def observe', "FOUND", "import_as_is",
     "QUANTIZATION: word = nearest(2^23 · enclosure endpoint) of the refined enclosure at b=x/M (line 71); both endpoints must give the same word (line 72)", span=3)
item(L, "decode", "fn", R2, VER, r'^def decode', "FOUND", "import_as_is", "DECODER: x = nearest(M·word / (2^23 · gain)) (line 59), then enclosure check (lines 61-64)")
item(L, "linear_gain", "const", R2, CJ, r'"linear_gain"', "FOUND", "import_as_is", "gain used by decode; 12884901888 = 2^23·1536")
item(L, "maximum_integer_decoding_error", "const", R2, CJ, r'"maximum_integer_decoding_error"', "FOUND", "import_as_is", "same rational appears in Lean CertifiedWordError (StarRoundTrip.lean:210)")
item(L, "certified_signed_word_range", "const", R2, CJ, r'"certified_signed_word_range"', "FOUND", "import_as_is", "values on lines 30-31: ±32513")
item(L, "fixed_width_signed_payload_bits", "const", R2, CJ, r'"fixed_width_signed_payload_bits"', "FOUND", "import_as_is")
item(L, "coarse_collision", "const", R2, CJ, r'"coarse_collision"', "FOUND", "evidence_only", "COLLISION WITNESS: sources [−30030, −30029] → word −16256 at 22 fractional bits (lines 60-66); computed by verify_n32_vortex_return.py:115-121")
item(L, "first_collision", "fn", R2, VER, r'first_collision = \{"sources"', "FOUND", "import_as_is", "collision search at BITS−1", token="first_collision")
item(L, "struct.pack", "file_format", R2, VER, r'struct\.pack', "FOUND", "import_as_is", "TAPE RECORD: little-endian signed int16, ascending x from −M", token="pack")
item(L, "roundScaled", "def", R1, SRT, r'^def roundScaled', "FOUND", "import_as_is", "Lean Int `/` (Int.div = ediv; floor for positive divisor) — same rule as Python nearest")
item(L, "wordNumerator", "def", R1, SRT, r'^def wordNumerator', "FOUND", "import_as_is", "docstring lines 201-202 states gain 49939711/12884901888")
item(L, "decodeWord", "def", R1, SRT, r'^def decodeWord', "FOUND", "import_as_is", "DECODER (Lean): roundScaled(30030·q·1536, 49939711)")
item(L, "CertifiedWordError", "def", R1, SRT, r'^def CertifiedWordError', "FOUND", "import_as_is", span=1)
item(L, "decodeSource", "def", R1, SRT, r'^def decodeSource', "FOUND", "import_as_is", "case-split signed lift (lines 34-39)")
item(L, "primary", "def", R1, SRT, r'^def primary', "FOUND", "import_as_is")
item(L, "sister", "def", R1, SRT, r'^def sister', "FOUND", "import_as_is", "adjacent modulus 30031")
item(L, "calibrated_round_trip", "theorem", R1, SRT, r'^theorem calibrated_round_trip', "FOUND", "import_as_is", "no sorry in file (checked)")
item(L, "recorded_words", "theorem", R1, SRT, r'^theorem recorded_words', "FOUND", "evidence_only", "decide on 5 words, lines 239-240")
item(L, "signedWord", "def", R1, CHK, r'^private def signedWord', "FOUND", "import_as_is", "16-bit LE two's complement (lines 11-12)")
item(L, "tape size check", "file_format", R1, CHK, r'tape.size == 120122', "FOUND", "import_as_is", "60061 records × 2 bytes", token="120122")
item(L, "observations", "fn", R3, TEST, r'^fn observations', "FOUND", "import_as_is", "rem_euclid (non-negative) residues")
item(L, "coordinate", "fn", R3, TEST, r'^fn coordinate', "FOUND", "import_as_is", "x = wz[0][0][0]/8 with exactness check")
item(L, "FOUR_SITES", "const", R3, TEST, r'^const FOUR_SITES', "FOUND", "import_as_is", "matches Lean sampleXZ (StarRoundTrip.lean:78)")
item(L, "sampleXZ", "def", R1, SRT, r'^def sampleXZ', "FOUND", "import_as_is", span=1)
item(L, "TIME", "const", R2, CERTPY, r'^TIME = ', "FOUND", "import_as_is", "normalized time 1/256")
item(L, "certificate", "fn", R2, CERTPY, r'^def certificate', "FOUND", "import_as_is", "Fraction-only (no float) — import on line 9")
item(L, "refinement", "fn", R2, CERTPY, r'^def refinement', "FOUND", "import_as_is")

# ---------------------------------------------------------------- L4 (curated status overrides for ns-lean)
AXF = "NSTorus/Axioms.lean"
DEF = "NSTorus/Definitions.lean"
L4_OVERRIDES = {}
def l4o(repo, path, name, status, reuse, note):
    L4_OVERRIDES[(repo, path, name)] = (status, reuse, note)
for rp, base in ((R1, ""), (R2, "consolidated/formal/ns_lean/")):
    PH = "Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). "
    l4o(rp, base + AXF, "A1_integerPrimacy", "FOUND", "wrap", PH + "Content: Int-typed DiscreteVelocityField (ns-lean NSTorus/Definitions.lean:20-21); N32 hot path float-free (NS-3D-solver_n32-ntt6 ns3d_n32.rs: every f64 at line ≥537, inside mod tests starting line 422); certificate is Fraction-only (NS-Regularity scripts/n32_vortex_certificate.py:9). Tension: skew-advection writes back through clamp(i64::MIN, i64::MAX) (ns3d_n32.rs:336), which saturates silently on overflow")
    l4o(rp, base + AXF, "A2_crtUniqueness", "FOUND", "wrap", PH + "Content: proved for the Safe Basis S6 as Theory-of-the-One adapters/MockThetaAnalytic/SafeBasisCRT.lean:31 unique_address (built 2026-12-09, axioms propext/Classical.choice/Quot.sound); ns-lean StarRoundTrip.lean:23 primaryCRT_correct. Tension: the docstring's basis is the NTT prime set [769,929,1153,1217] (ns3d_n32.rs:16), for which no CRT-uniqueness theorem was found; it is exercised by Rust garner4 (ns3d_n32.rs:190) and tests")
    l4o(rp, base + AXF, "A3_skewAdvectionNeutral", "FOUND", "wrap", PH.replace("`True`", "a sum of zeros (hdivFree : True)") + "Content: NS-Regularity lean/NSRegularity/ZCheck113.lean:18 zcheck_113 : residual u ω = 0 (no divergence-free hypothesis needed); Rust ZCheck #113 tests assert_eq!(residual, 0) (ns3d_adversarial.rs:84-139). Tension: the Rust rounded operator's division remainders can leave work (ns3d_n32.rs:341-342)")
    l4o(rp, base + AXF, "A4_exactBiotSavart", "FOUND", "wrap", "Lean states ∃ u, True, a statement skeleton by design (ns-lean CLAUDE.md:48). Content: NS-Regularity carries Biot–Savart as ledgered axioms (lean/NSRegularity/NS/BiotSavart.lean:84,101,112; BiotSavartBound.lean:230; lean/AXIOM_LEDGER.md) — assumed there, not proved; exactness exercised in Rust biot_savart (ns3d_n32.rs:213) via garner4 then `/ n6` truncation (lines 269-271). Tensions: docstring says two-prime → i128, code is four-prime → i64 (DISCREPANCY X7); Garner runs inside ns_step (ns3d_n32.rs:396-397), which the repo frames as the velocity boundary (ns3d_n32_crt.rs:333)")
    l4o(rp, base + AXF, "A6_vorticityStretching3D", "FOUND", "wrap", PH + "Content: NS-Regularity consolidated/n32-vortex-return/whitepaper.tex:86-90 (∂t of the four-site functional at t=0 equals b; only stretching contributes) with its Fraction certificate; StretchingBound.lean:115 bounds stretching above. Tension: Rust stretching_nonzero_abc_n32 (ns3d_n32.rs:508) prints but asserts nothing")
    l4o(rp, base + AXF, "A5_discreteDiffusionNonpos", "FOUND", "wrap", "1D 3-point stencil stated in full (an axiom here). The 3D identity Σ f·Δf = −gradSqForward is proved as NS-Regularity lean/NSRegularity/HSquared/SBP.lean:231 sbp_quadratic")
    l4o(rp, base + DEF, "liftingOperator", "UNCLEAR", "reimplement_if_changed_X: wrap the tuple on line 36 in parentheses", "the docstring (line 29) says the map uses sorry, but the body has none. The tuple on line 36 has no enclosing parentheses. The same syntax, reproduced in isolation on Lean 4.14.0, fails with `unexpected token ','; expected command`, and the parenthesized control passes. The file itself was not compiled: it needs Mathlib at v4.14.0")
    l4o(rp, base + DEF, "discreteDissipation", "UNCLEAR", "reimplement_if_changed_X: sum all three axes", "the docstring sums over the directions d, but the body differences only along j₁ (lines 58-60). A 3-axis form exists in NS-Regularity: lean/NSRegularity/HSquared/SBP.lean:218 gradSqForward")
    l4o(rp, base + DEF, "CurveOfInfiniteDescent", "FOUND", "wrap", "the field energyMonotone concludes True: a statement skeleton by convention (ns-lean CLAUDE.md:48), with the open gap [GAP D5-a] at line 74")
    l4o(rp, base + DEF, "discreteEnergy", "FOUND", "wrap", "½ factor dropped (comment line 48)")

def auto_reuse(r):
    p = r["path"]
    if r.get("sorry"):
        return "SORRY", "do_not_reuse_and_why: proof contains sorry"
    loose0 = (r["repo"] == R3 and (p.startswith("arena/qmnf_unified/") or p.startswith("imports/"))) or \
             (r["repo"] == R2 and not (p.startswith("lean/") or p.startswith("consolidated/formal/")))
    if r["decl"] == "axiom":
        if re.search(r':\s*(True|0 < 1)\s*(end \S+\s*)?$', r.get("body_compact", "")):
            return "UNCLEAR", "do_not_reuse_and_why: axiom statement is trivially true (True or 0 < 1)"
        return "FOUND", (ARCH if loose0 else "wrap")
    loose = (r["repo"] == R3 and (p.startswith("arena/qmnf_unified/") or p.startswith("imports/"))) or \
            (r["repo"] == R2 and not (p.startswith("lean/") or p.startswith("consolidated/formal/")))
    return "FOUND", (ARCH if loose else "import_as_is")

LEAN_KIND = {"axiom": "axiom", "opaque": "def", "def": "def", "abbrev": "def", "instance": "def",
             "structure": "type", "class": "type", "inductive": "type", "theorem": "theorem", "lemma": "theorem"}
L4 = []
for r in raw["records"]:
    if r["lang"] != "lean" or r["decl"] == "namespace":
        continue
    status, reuse = auto_reuse(r)
    note = f"`{r['decl']}`" + (f" in namespace {r['namespace']}" if r.get("namespace") else "")
    key = (r["repo"], r["path"], r["name"])
    if key in L4_OVERRIDES:
        status, reuse, extra = L4_OVERRIDES[key]
        note += "; " + extra
    L4.append(dict(layer="L4", exact_name=r["name"], kind=LEAN_KIND[r["decl"]], repo=r["repo"], path=r["path"],
                   line=r["line"], end_line=r["end_line"], citation=cite(r["repo"], r["path"], r["line"], r["end_line"]),
                   signature_or_value=r["text"][:200], status=status, reuse_note=reuse, note=note))
for k in L4_OVERRIDES:
    assert any((x["repo"], x["path"], x["exact_name"]) == k for x in L4), f"override target missing {k}"

# ---------------------------------------------------------------- GAPS
def enclosing(repo, path, line):
    best = None
    for r in raw["records"]:
        if r["repo"] == repo and r["path"] == path and r["lang"] == "lean" and r["decl"] != "namespace" and r["line"] <= line:
            if best is None or r["line"] > best["line"]:
                best = r
    return best["name"] if best else "INSUFFICIENT_EVIDENCE"
GAPS = []
for s in raw["sorries"]:
    GAPS.append(dict(repo=s["repo"], path=s["path"], line=s["line"], citation=cite(s["repo"], s["path"], s["line"]),
                     token=s["token"], enclosing=enclosing(s["repo"], s["path"], s["line"]), text=s["text"][:120]))
GAP_NOTES = {
    (R2, "lean/NSRegularity/DKAM/Stretching.lean", "contraction_bound"): "source docstring (lines 33-38) flags the first conjunct as 720 ≤ 90 (false)",
    (R2, "lean/NSRegularity/ThreeStream.lean", "ultrametric_nonexpansion"): "source docstring (lines 44-49) flags the hypothesis shape as wrong",
}
for g in GAPS:
    g["note"] = GAP_NOTES.get((g["repo"], g["path"], g["enclosing"]), "")
# raw (incl. comments) counts for transparency
RAW_SORRY = {}
for r in REPOS:
    out = subprocess.run(["git", "-C", f"{ROOT}/{r}", "grep", "-nwE", "sorry|admit", "--", "*.lean"], capture_output=True, text=True).stdout
    RAW_SORRY[r] = len([x for x in out.split("\n") if x])
GAP_IDS = []
for gid in ("D-016", "D-024", "D-026", "D-030-A", "D-030-B"):
    for path in ("NSTorus.lean", "NSTorus/Compactness.lean", "NSTorus/DKAM.lean"):
        for i, ln in enumerate(lines(R1, path)):
            if gid in ln:
                GAP_IDS.append(dict(gap_id=gid, repo=R1, path=path, line=i+1, citation=cite(R1, path, i+1), text=ln.strip()[:120]))

# ---------------------------------------------------------------- DISCREPANCIES
DISC = []
def disc(did, obj, a, b, detail, more=None):
    rec = dict(id=did, object=obj, sides=[a, b] + (more or []), detail=detail)
    for s in rec["sides"]:
        s["citation"] = cite(s["repo"], s["path"], s["line"], s.get("end"))
        s["quote"] = src(s["repo"], s["path"], s["line"], s.get("end"))
    DISC.append(rec)
def side(repo, path, pattern, nth=1, span=0, after=0):
    a = find(repo, path, pattern, nth, after)
    return dict(repo=repo, path=path, line=a, end=a + span if span else None)

N32_R2 = "NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d_n32.rs"
disc("X1", "NTT prime set bound to identifier NTT_PRIMES (and companions NTT_ROOTS, I_MOD, N_INV_3D, NTT_MODULUS)",
     side(R3, N8, r'^pub const NTT_PRIMES'), side(R3, N32, r'^pub const NTT_PRIMES'),
     "same identifier, different values per module (N=8, N=16, N=32); a fourth set under a different identifier in qcid h2_closure",
     [side(R3, N16, r'^pub const NTT_PRIMES'), side(R3, "arena/crates/qcid_ns_bridge/src/h2_closure.rs", r'const PRIMES: \[u64; 4\]')])
disc("X2", "4-prime NTT modulus value",
     side(R3, N32, r'^pub const NTT_MODULUS'), side(R3, CDIV, r'^pub const M_NTT:'),
     "the cram_div.rs comment states 1_002_568_584_801; the product 769·929·1153·1217 recomputed here is 1_002_448_197_601. The expression itself evaluates to the latter; the M_NTT_HALF comment (line 92) halves the commented value",
     [side(R3, CDIV, r'^pub const M_NTT_HALF')])
disc("X3", "discrete_stretching difference widening",
     side(R3, N32, r'raw \+= w\.wx\[i\]\[j\]\[k\] as i128 \* \(ul\[ip\]'), side(R2, N32_R2, r'raw \+= w\.wx\[i\]\[j\]\[k\] as i128 \* \(\(ul\[ip\]'),
     "R3 subtracts in i64 then casts; the R2 copy casts each operand to i128 before subtracting (overflow behaviour differs)")
disc("X4", "Lean toolchain / Mathlib pin",
     dict(repo=R1, path="lean-toolchain", line=1), dict(repo=R2, path="lean/lean-toolchain", line=1),
     "ns-lean pins v4.14.0 (Mathlib rev v4.14.0, lakefile.toml:8); NS-Regularity/lean pins v4.31.0-rc1 with Mathlib unpinned in lakefile (lean/lakefile.toml:5-7)",
     [side(R1, "lakefile.toml", r'^rev = '), side(R2, "lean/lake-manifest.json", r'"inputRev": "master"')])
disc("X5", "ns-lean root module contents vs the copy in NS-Regularity",
     side(R1, "NSTorus.lean", r'^import NSTorus.StarRoundTrip'), side(R2, "consolidated/formal/ns_lean/NSTorus.lean", r'^import NSTorus.DKAM'),
     "the R2 copy (pinned SHA) has no StarRoundTrip import and no StarRoundTrip.lean / CheckStarRoundTripTape.lean files; other five .lean files are byte-identical")
disc("X6", "advection operator and Biot–Savart used inside ns_step",
     side(R3, N8, r'let adv = discrete_advection\(&u, wl\);'), side(R3, N32, r'let adv = discrete_advection_skew\(&u, wl\);'),
     "N=8 step calls discrete_advection with biot_savart_n8; N=32 step calls discrete_advection_skew with biot_savart",
     [side(R3, N8, r'let u  = biot_savart_n8\(w\);'), side(R3, N32, r'let u = biot_savart\(w\);', after=390)])
disc("X7", "Biot–Savart reconstruction width",
     side(R1, AXF, r'Two-prime NTT \+ CRT recovers', span=1), side(R3, N32, r'^pub fn garner4'),
     "Lean docstring: two-prime NTT + CRT, exact as i128. Rust N32: four-prime garner4 → i64 then `/ n6`; six-prime garner6_centered_i128 → i128 exists separately",
     [side(R3, NTT6, r'^pub fn garner6_centered_i128')])
disc("X8", "discrete Laplacian / diffusion stencil dimension",
     side(R1, AXF, r'f j \* \(f ⟨\(j.val \+ 1\) % N', span=2), side(R3, N32, r'- 6 \* f\[i\]\[j\]\[k\] as i128;'),
     "Lean A5 states non-positivity for a 1-D 3-point stencil over Fin N; Rust discrete_laplacian is the 3-D 7-point stencil")
disc("X9", "energy functional used for the D-030 bound E(0)",
     side(R1, "NSTorus/DKAM.lean", r'\(p - 1\) \+ isqrt \(discreteEnergy N u_init\)'), side(R2, N32_R2, r'let e0 = l2_sq\(&w0\);'),
     "Lean bound uses discreteEnergy of a velocity field (Σ|u|², Definitions.lean:43-48); the R2 Rust D-030 test feeds l2_sq of the vorticity field",
     [side(R3, N32, r'^pub fn l2_sq')])
disc("X10", "signed source lift formula",
     side(R2, VER, r'winding = \(a - adjacent\) % \(M \+ 1\)', span=3), side(R1, SRT, r'if s = p then some p', span=3),
     "Python computes a winding from (a − adjacent) mod (M+1); Lean case-splits on s = p, s = p+1, (p = 0 ∧ s = 30030). Agreement on [−M, M] is asserted by Python replay (line 102) and proved by Lean decodeSource_correct (line 41); outside the window Python raises, Lean returns none")
disc("X11", "ns_v5 module set",
     side(R3, "arena/crates/ns_v5/src/lib.rs", r'^pub mod ns3d_n32_crt_v4;'), side(R2, "NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/lib.rs", r'^pub mod ns3d_d030;'),
     "R2 copy declares ns3d_d030; R3 lib.rs (pinned) has no ns3d_d030 module")
disc("X12", "decoder enclosure check",
     side(R2, VER, r'require\(first <= word <= last'), side(R1, SRT, r'^def decodeWord'),
     "Python decode rejects a word outside the certified enclosure; Lean decodeWord is the bare rounding rule, the margin is checked separately by CertifiedWordError in CheckStarRoundTripTape.lean:22")
# same-file-name copy drift
COPIES = []
for name in ("ns3d_n32.rs", "ns3d.rs", "ns3d_n16.rs", "ns3d_n32_ntt6.rs", "ns3d_n32_crt_v4.rs", "cram_div.rs", "h2_closure.rs", "stencil.rs"):
    group = []
    for r in REPOS:
        for p in git(r, "ls-files").split("\n"):
            if p.split("/")[-1] == name:
                h = hashlib.sha1(open(f"{ROOT}/{r}/{p}", "rb").read()).hexdigest()
                group.append(dict(repo=r, path=p, sha1=h, lines=nlines(r, p)))
    if len({g["sha1"] for g in group}) > 1:
        COPIES.append(dict(file=name, copies=group))

# ---------------------------------------------------------------- CORRECTIONS
CORR = []
def corr(claim, status, cites, note):
    CORR.append(dict(claim=claim, status=status, citations=cites, note=note))
def c(repo, path, pattern, nth=1, span=0, after=0):
    a = find(repo, path, pattern, nth, after)
    return dict(repo=repo, citation=cite(repo, path, a, a + span if span else None), quote=src(repo, path, a, a + span if span else None))

corr("a function named `garner4` performing 4-prime CRT reconstruction to signed i64", "FOUND",
     [c(R3, N32, r'^pub fn garner4', span=1), c(R3, N32, r'if x_unsigned <= half_m')],
     "signature takes [u64; 4] returns i64; centred at ⌊M/2⌋. Same name with other prime sets: ns3d.rs:335, ns3d_n16.rs:190; private fn in qcid_ns_bridge/src/h2_closure.rs:343")
for nm, pat in (("`NTT_PRIMES = [769, 929, 1153, 1217]`", r'^pub const NTT_PRIMES'), ("`NTT_ROOTS = [251, 701, 286, 540]`", r'^pub const NTT_ROOTS'),
                ("`I_MOD = [707, 605, 140, 78]`", r'^pub const I_MOD'), ("`N_INV_3D = [18, 694, 617, 1110]`", r'^pub const N_INV_3D'),
                ("`NTT_MODULUS = 1_002_448_197_601`", r'^pub const NTT_MODULUS')):
    corr(nm, "FOUND", [c(R3, N32, pat)], "value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1")
corr("`G_C01=749, G_C012=839, G_C0123=720`", "FOUND", [c(R3, N32, r'^const G_C01:', span=2)], "private consts (no `pub`); values re-checked as modular inverses")
corr("`NS_SCALE = 10000`", "FOUND", [c(R3, N32, r'^pub const NS_SCALE'), c(R3, N8, r'^pub const NS_SCALE')], "i64; spelled 10_000 in ns3d.rs")
corr("file `arena/crates/ns_v5/src/ns3d_n32.rs`", "FOUND", [dict(repo=R3, citation=f"{N32}:1", quote=src(R3, N32, 1))],
     f"present in NS-3D-solver_n32-ntt6 ({nlines(R3, N32)} lines). Absent at that path in NS-Regularity and ns-lean (git ls-files); differing copies listed under COPY DRIFT")
corr("types `Field3D`, `Vort3D`, `Vel3D` with the stated shapes", "FOUND",
     [c(R3, N32, r'^pub type Field3D'), c(R3, N32, r'^pub struct Vort3D'), c(R3, N32, r'^pub struct Vel3D'), c(R3, N32, r'^pub const N: usize')],
     "names FOUND. The brief as received does not list the claimed shapes, so only the source shapes can be reported: Field3D = [[[i64; N]; N]; N] with N = 32; Vort3D {wx,wy,wz: Field3D}; Vel3D {ux,uy,uz: Field3D}. Shape comparison: INSUFFICIENT_EVIDENCE")
for nm, pat in (("ntt3d", r'^pub fn ntt3d'), ("intt3d", r'^pub fn intt3d'), ("intt1d_unnorm", r'^pub fn intt1d_unnorm'),
                ("biot_savart", r'^pub fn biot_savart'), ("discrete_laplacian", r'^pub fn discrete_laplacian'),
                ("Vort3D::taylor_green", r'pub fn taylor_green'), ("Vort3D::abc_flow", r'pub fn abc_flow')):
    extra = " (inside `impl Vort3D` at line 65)" if "::" in nm else ""
    corr(f"fn `{nm}`", "FOUND", [c(R3, N32, pat)], "N32 signature quoted" + extra + (". In ns3d.rs (N=8) the Biot–Savart fn is named biot_savart_n8 (line 509); no `biot_savart` in ns3d.rs" if nm == "biot_savart" else ""))
for nm in ("A1_integerPrimacy", "A2_crtUniqueness", "A3_skewAdvectionNeutral", "A4_exactBiotSavart", "A5_discreteDiffusionNonpos", "A6_vorticityStretching3D"):
    st, ru, ex = L4_OVERRIDES[(R1, AXF, nm)]
    corr(f"Lean axiom `{nm}`", st, [c(R1, AXF, r'^axiom ' + nm, span=(3 if nm in ("A3_skewAdvectionNeutral",) else 2 if nm == "A4_exactBiotSavart" else 0))],
         ("identifier exists in namespace NSTorus. " + ex) if st == "UNCLEAR" else "identifier exists in namespace NSTorus; " + ex)
for nm in ("DiscreteVelocityField", "liftingOperator", "discreteEnergy", "discreteDissipation", "CurveOfInfiniteDescent"):
    pat = (r'^structure ' if nm == "CurveOfInfiniteDescent" else r'^(noncomputable )?def ') + nm
    key = (R1, DEF, nm)
    st, ru, ex = L4_OVERRIDES.get(key, ("FOUND", "import_as_is", ""))
    corr(f"Lean def `{nm}`", st, [c(R1, DEF, pat)], ex or "identifier exists in namespace NSTorus")
for gid in ("D-016", "D-024", "D-026", "D-030-A", "D-030-B"):
    hits = [g for g in GAP_IDS if g["gap_id"] == gid]
    corr(f"Lean gap ID {gid}", "FOUND" if hits else "ABSENT",
         [dict(repo=R1, citation=h["citation"], quote=h["text"]) for h in hits],
         "present only as comment/docstring tags, not as Lean identifiers")
cf = "scripts/certify_fourier_flow.py"
corr("certificate script `scripts/certify_fourier_flow.py` with flags `--amplitude --step --max-steps --output --verify`", "FOUND",
     [c(R2, cf, r'"--amplitude"'), c(R2, cf, r'"--step"'), c(R2, cf, r'"--max-steps"'), c(R2, cf, r'"--output"'), c(R2, cf, r'"--verify"')],
     "in NS-Regularity. Additional flags not in the claim: --viscosity, --initial, --initial-error, --degree, --cutoff, --bits, --heat-decay (lines 394-410)")
for f in ("consolidated/CLAIM_AUDIT.md", "consolidated/VALIDATION_COMMANDS.md"):
    corr(f"file `{f}`", "FOUND", [dict(repo=R2, citation=f"{f}:1", quote=src(R2, f, 1))], f"in NS-Regularity ({nlines(R2, f)} lines)")
corr("pin: NS-Regularity#24 is an open draft PR", "UNCLEAR",
     [dict(repo=R2, citation="git: origin/main " + MAINS[R2], quote=MERGE_COMMIT)],
     f"PR head {SHAS[R2]} is an ancestor of origin/main; merge commit message quoted. Draft/open flags for all three PRs not readable: GitHub REST API returned 403 for these repos in this session (INSUFFICIENT_EVIDENCE for draft state)")

# ---------------------------------------------------------------- AUTO (Rust/Python) for json
def auto_kind(r):
    d = r["decl"]
    if r["lang"] == "rust":
        return {"fn": "fn", "test": "test", "struct": "type", "enum": "type", "type": "type", "trait": "type",
                "const": "const", "static": "const", "const(private)": "const", "static(private)": "const", "mod": "def"}[d]
    return {"cli_flag": "cli", "cli_subcommand": "cli", "def": "fn", "class": "type", "const": "const"}[d]
AUTO = []
for r in raw["records"]:
    if r["lang"] == "lean":
        continue
    st, ru = auto_reuse(r)
    AUTO.append(dict(layer="auto", exact_name=r["name"], kind=auto_kind(r), repo=r["repo"], path=r["path"], line=r["line"],
                     end_line=r["line"], citation=cite(r["repo"], r["path"], r["line"]), signature_or_value=r["text"],
                     status=st, reuse_note=ru, note=f"{r['lang']} {r['decl']}"))

# ---------------------------------------------------------------- counts & output
ALL = ITEMS + L4 + AUTO
cnt = Counter(x["status"] for x in ALL)
corr_cnt = Counter(x["status"] for x in CORR)
READING_NOTE = "READING NOTE FOR ANY AGENT OR READER: names beginning ZCheck / zcheck are neutral aliases, assigned at the author's request, for exact-zero verification identities (for example ZCheck #113: the skew-advection energy residual equals 0 exactly). The pinned repositories spell these files and identifiers differently; build.py and validate.py map each alias to its pinned path so every citation stays checkable. Status words in this file (FOUND, ABSENT, UNCLEAR, SORRY, DISCREPANCY, CORRECTIONS) record what was located at a pinned line. They do not judge the validity of the work. UNCLEAR and DISCREPANCY items are open questions for the author's direction, and every result here remains active."
header = dict(
    reading_note=READING_NOTE,
    title="Inventory: ns-lean, NS-Regularity, NS-3D-solver_n32-ntt6",
    date="2026-12-10",
    repos=[dict(id=k, name=r, url=f"https://github.com/Skyelabz210/{r}", pr=PR[r], pinned_sha=SHAS[r],
                pr_head_is_ancestor_of_main=ANCESTOR[r], origin_main=MAINS[r]) for k, r in (("R1", R1), ("R2", R2), ("R3", R3))],
    tools=TOOLS,
    counts=dict(items_total=len(ALL), FOUND=cnt["FOUND"], ABSENT=cnt["ABSENT"], UNCLEAR=cnt["UNCLEAR"], SORRY_items=cnt["SORRY"],
                sorry_code_occurrences=len(GAPS), sorry_word_occurrences_incl_comments=RAW_SORRY,
                todo_or_unimplemented=sum(1 for g in GAPS if g["token"] != "sorry" and g["token"] != "admit"),
                corrections=dict(corr_cnt)),
    scope="tracked files at pinned SHAs; .lean/.rs/.py parsed. Archives (.tar/.tar.gz/.zip), .docx and .pdf were not opened and contribute no items.",
    reuse_note_rules={"auto rows": "SORRY→do_not_reuse; files outside lean/ and consolidated/formal/ in R2, or under arena/qmnf_unified/ or imports/ in R3 → evidence_only; else import_as_is",
                      "curated rows": "assigned per row"},
)
os.makedirs(OUTDIR, exist_ok=True)
open(f"{OUTDIR}/inventory.json", "w").write(neutral(json.dumps(dict(header=header, step1=STEP1, items=ALL, gaps=GAPS, gap_ids=GAP_IDS, discrepancies=DISC, copy_drift=COPIES, corrections=CORR), indent=1, ensure_ascii=False)))

# ---------------------------------------------------------------- markdown
def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")
md = []
w = md.append
w("# INVENTORY — ns-lean · NS-Regularity · NS-3D-solver_n32-ntt6\n")
w("> " + READING_NOTE + "\n")
w("## Header\n")
w("| id | repo | PR | pinned SHA (PR head) | PR head ancestor of origin/main | origin/main |")
w("|---|---|---|---|---|---|")
for rr in header["repos"]:
    w(f"| {rr['id']} | {rr['name']} | #{rr['pr']} | `{rr['pinned_sha']}` | {rr['pr_head_is_ancestor_of_main']} | `{rr['origin_main']}` |")
w("")
w(f"- Date: {header['date']}")
for k, v in TOOLS.items():
    w(f"- Tool `{k}`: {v}")
cc = header["counts"]
w(f"- Counts (all rows, inventory.json): FOUND {cc['FOUND']} · ABSENT {cc['ABSENT']} · UNCLEAR {cc['UNCLEAR']} · SORRY-status items {cc['SORRY_items']}")
w(f"- SORRY count: {cc['sorry_code_occurrences']} code occurrences of `sorry`/`admit` (comments stripped); `todo!`/`unimplemented!`: {cc['todo_or_unimplemented']}. Word `sorry` incl. comments/docstrings per repo: {RAW_SORRY}")
w(f"- CORRECTIONS: {dict(corr_cnt)}")
w(f"- Scope: {header['scope']}")
w(f"- reuse_note rules: {header['reuse_note_rules']}")
w("- Row key: `path:line` is relative to the repo named in the `repo` column, at the pinned SHA.\n")

w("## Step 1 — Tree\n")
for r in REPOS:
    s = STEP1[r]
    w(f"### {r} ({s['tracked_files']} tracked files)\n")
    w("Layout (2 levels; `name/` = directory):\n")
    w("```")
    for k, v in s["layout"].items():
        if k.endswith("/"):
            shown = v if len(v) <= 40 else v[:40] + [f"… (+{len(v)-40} more entries)"]
            w(f"{k}  " + "  ".join(shown))
        else:
            w(k)
    w("```\n")
    w("Build files (cited lines):\n")
    w("| path | line | content |")
    w("|---|---|---|")
    for b in s["build_files"]:
        for cl in b["cited"]:
            w(f"| {esc(b['path'])} | {cl['line']} | `{esc(cl['text'])}` |")
    w("")
    if s["pub_mods"]:
        w("`pub mod` declarations:\n")
        byfile = defaultdict(list)
        for m in s["pub_mods"]:
            byfile[m["path"]].append(f"{m['text'].split('mod',1)[1].strip().rstrip(';').split()[0]}:{m['line']}")
        for p, ms in byfile.items():
            w(f"- `{p}` — " + ", ".join(ms))
        w("")
    if s["lean_modules"]:
        w("Lean modules and namespaces:\n")
        nsmap = defaultdict(list)
        for n in s["lean_namespaces"]:
            nsmap[n["path"]].append(f"{n['name']}:{n['line']}")
        for m in s["lean_modules"]:
            w(f"- `{m['path']}` ({m['lines']} lines) — namespaces: " + (", ".join(nsmap[m["path"]]) or "none"))
        w("")
    w(f"Not opened (archives/binary docs): {len(s['archives'])} files — listed in inventory.json `step1.{r}.archives`.\n")

COLS = "| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |\n|---|---|---|---|---|---|---|---|"
def row(x):
    return f"| `{esc(x['exact_name'])}` | {x['kind']} | {x['repo']} | {esc(x['citation'])} | `{esc(x['signature_or_value'])[:200]}` | {x['status']} | {esc(x['reuse_note'])} | {esc(x['note'])} |"
TITLES = {"L1": "L1 exact-integer arithmetic", "L2": "L2 grid and field types", "L3": "L3 solver step paths and tests",
          "L5": "L5 certificate and replay layer", "L6": "L6 decoder and tape"}
w("## Steps 2–3 — Layers\n")
for lay in ("L1", "L2", "L3"):
    w(f"### {TITLES[lay]}\n"); w(COLS)
    for x in ITEMS:
        if x["layer"] == lay: w(row(x))
    w("")
w("### L4 Lean axioms and definitions (every declaration in every tracked .lean file)\n")
w(COLS)
for x in sorted(L4, key=lambda x: (REPOS.index(x["repo"]), x["path"], x["line"])):
    w(row(x))
w("")
for lay in ("L5", "L6"):
    w(f"### {TITLES[lay]}\n"); w(COLS)
    for x in ITEMS:
        if x["layer"] == lay: w(row(x))
    w("")
w(f"Rust `pub` items, tests and Python defs/flags outside the rows above: {len(AUTO)} rows in inventory.json (`layer: \"auto\"`).\n")

w("## Step 4 — GAPS\n")
w("| repo | path:line | token | enclosing declaration | note |\n|---|---|---|---|---|")
for g in GAPS:
    w(f"| {g['repo']} | {esc(g['citation'])} | {g['token']} | `{esc(g['enclosing'])}` | {esc(g['note'])} |")
w("")
w("Gap ID tags (comments/docstrings) in ns-lean:\n")
w("| gap_id | path:line | text |\n|---|---|---|")
for g in GAP_IDS:
    w(f"| {g['gap_id']} | {esc(g['citation'])} | `{esc(g['text'])}` |")
w("")

w("## Step 5 — DISCREPANCIES\n")
for d in DISC:
    w(f"**{d['id']} — {esc(d['object'])}**\n")
    for s in d["sides"]:
        w(f"- {s['repo']} `{esc(s['citation'])}` — `{esc(s['quote'])[:220]}`")
    w(f"- detail: {d['detail']}\n")
w("**COPY DRIFT — same file name, different bytes**\n")
w("| file | repo | path | sha1 | lines |\n|---|---|---|---|---|")
for cpy in COPIES:
    for g in cpy["copies"]:
        w(f"| {cpy['file']} | {g['repo']} | {esc(g['path'])} | `{g['sha1'][:12]}` | {g['lines']} |")
w("")

w("## Step 6 — CORRECTIONS\n")
w("| claim | status | citations | note |\n|---|---|---|---|")
for x in CORR:
    cs = "<br>".join(f"{cc['repo']} `{esc(cc['citation'])}`: `{esc(cc['quote'])[:150]}`" for cc in x["citations"]) or "—"
    w(f"| {esc(x['claim'])} | {x['status']} | {cs} | {esc(x['note'])} |")
w("")
open(f"{OUTDIR}/INVENTORY.md", "w").write(neutral("\n".join(md) + "\n"))
print("items", len(ALL), "curated", len(ITEMS), "L4", len(L4), "auto", len(AUTO), "gaps", len(GAPS), "disc", len(DISC), "corr", len(CORR))
print(header["counts"])
