"""Build and audit the local proof modules against the pinned Theory revision."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = '507b0328421f44f58ec750edf098cefe1dd5f6df'
MATHLIB = '3bdc7047b97538f795b725dc0713c28c0f53ed10'
LEAN = '2fcce7258eeb6e324366bc25f9058293b04b7547'
HERE = Path(__file__).resolve().parent
STANDARD = {'propext', 'Classical.choice', 'Quot.sound'}


def output(*command):
    return subprocess.check_output(command, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('repo', 'compiler', 'adapter_cache', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    repo, compiler, cache, out = (getattr(args, key).resolve()
        for key in ('repo', 'compiler', 'adapter_cache', 'out'))
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Choose an empty build output directory.')
    out.mkdir(parents=True, exist_ok=True)
    adapter = repo / 'adapters/MockThetaAnalytic'
    packages = cache / '.lake/packages'
    version = output(compiler, '--version')
    assert output('git', '-C', repo, 'rev-parse', 'HEAD') == BASE
    assert ('4.27.0-rc1' in version and LEAN in version)
    manifest = json.loads((adapter / 'lake-manifest.json').read_text())
    math_pin = next(p['rev'] for p in manifest['packages'] if p['name'] == 'mathlib')
    assert math_pin == MATHLIB == output('git','-C',packages/'mathlib','rev-parse','HEAD')
    print(BASE, MATHLIB, version, flush=True)
    evidence = repo / 'evidence/current/cram-research-cycle'
    dirs = [HERE, repo/'formal/universal', evidence/'p04-rank-specializations', evidence/'p02-p03']
    audit = {}
    compiled = []

    def check_source(path):
        if path.is_relative_to(repo) and not path.is_relative_to(HERE) and not path.is_relative_to(out):
            original = subprocess.check_output(['git', '-C', repo, 'show',
                BASE + ':' + str(path.relative_to(repo))])
            assert original == path.read_bytes(), path
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def compile_mod(path, lean_path):
        digest = check_source(path)
        print('build', path.name, digest, flush=True)
        proc = subprocess.run([compiler, '-DwarningAsError=true', '--root='+str(path.parent),
            '-o', out/(path.stem+'.olean'), path], env=dict(os.environ, LEAN_PATH=lean_path),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(proc.stdout, end='', flush=True)
        proc.check_returncode()
        assert 'sorryAx' not in proc.stdout
        for name, ax in re.findall(r"'([^'\n]+)' depends on axioms:\s*\[([^\]]*)\]", proc.stdout):
            found = {s.strip() for s in ax.split(',') if s.strip()}
            assert found <= STANDARD, (name, found)
            audit[name] = sorted(found)
        for name in re.findall(r"'([^'\n]+)' does not depend on any axioms", proc.stdout):
            audit[name] = []
        compiled.append({'module':path.stem, 'source_sha256':digest})

    done = set()

    def core(name):
        if name in done or name in {'Std', 'Lean', 'Init'}:
            return
        path = next((d/(name+'.lean') for d in dirs if (d/(name+'.lean')).is_file()), None)
        if path is None:
            raise ValueError('Missing source module '+name)
        for dep in re.findall(r'^import (\w+)', path.read_text(), re.M):
            core(dep)
        done.add(name)
        compile_mod(path, str(out))

    core('LoopAudit')
    math_paths = sorted(packages.glob('*/.lake/build/lib/lean'))
    lp = os.pathsep.join(str(p) for p in [out,*math_paths] if p.is_dir())
    for name in ('FranklinRows','ShadowReadings','ShadowParity'):
        compile_mod(adapter/(name+'.lean'), lp)
    original = adapter/'ShadowPentagonal.lean'
    print('pinned original ShadowPentagonal.lean', check_source(original), flush=True)
    # The additive extension uses private lemmas inside their original module.
    staged = out/original.name
    staged.write_bytes(original.read_bytes()+(HERE/'FranklinSuffix.lean.inc').read_bytes())
    compile_mod(staged, lp)
    compile_mod(evidence/'c01-c02-p01/PentagonalBridge.lean', lp)
    compile_mod(HERE/'PartitionEuler.lean', lp)
    compile_mod(HERE/'RootSampling.lean', lp)
    for prefix, names in {
        'MockThetaAnalytic.ShadowPentagonal':['signed_subset_transform'],
        'KElimination.PartitionEuler':['finite_product_cancels','literal_coefficient_identity','literal_pentagonal_recurrence'],
        'KElimination.RootSampling':['recover_iff','root_period_alias'],
        'KElimination.LoopAudit':['source_window','first_source_alias','signed_window_controls'],
        'KElimination.CrankCharacter11':['crank_six_vanishes','seventh_crank_from_s8'],
        'KElimination.CoupledAnchors':['same_affine_readings_iff','combined_target_iff','resolution_eq_lcm_reduced'],
        'KElimination.IntegerSpecialization':['nonunit_chart_query','query_exact_signed_window','query_exact_of_source_window'],
        'KElimination.WindingEngine':['star_winding','transduction_from_sister']
    }.items():
        for name in names:
            assert prefix+'.'+name in audit, (prefix, name)
    receipt = {'baseline':BASE, 'lean':version, 'mathlib':MATHLIB, 'modules':compiled, 'axioms':audit}
    (out/'audit.json').write_text(json.dumps(receipt, sort_keys=True, indent=2)+'\n')
    print(f'PASS: {len(compiled)} modules compiled; {len(audit)} distinct named axiom reports.',flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run with assertions enabled.')
    main()
