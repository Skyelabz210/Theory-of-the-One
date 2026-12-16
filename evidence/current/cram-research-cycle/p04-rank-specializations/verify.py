"""Offline replay in a new directory. Requires the pinned checkout and compiler."""
import argparse
import hashlib
import pathlib
import re
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('repo', type=pathlib.Path)
    parser.add_argument('--lean', default='lean')
    args = parser.parse_args()
    here = pathlib.Path(__file__).resolve().parent
    manifest = here / 'SHA256SUMS'
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            digest, name = line.split('  ', 1)
            path = here / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise RuntimeError('changed file: ' + name)
    with tempfile.TemporaryDirectory(prefix='p04-lean-') as out:
        build = subprocess.run([sys.executable, '-I', here / 'build.py', args.repo,
                                '--lean', args.lean, '--out', out],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(build.stdout, end='')
        build.check_returncode()
    expected = set(re.findall(r'^#print axioms (\w+)$',
                              (here / 'Audit.lean').read_text(), re.M))
    reports = re.findall(r"'KElimination\.RankSeries\.(\w+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", build.stdout)
    if not expected or {name for name, _ in reports} != expected:
        raise RuntimeError('incomplete named audit')
    permitted = {'propext', 'Quot.sound', 'Classical.choice'}
    for name, axioms in reports:
        used = {x.strip() for x in axioms.split(',') if x.strip()}
        if not used.issubset(permitted):
            raise RuntimeError('unexpected axiom in ' + name)
    print('named axiom reports checked:', len(expected), flush=True)
    subprocess.run([sys.executable, '-I', here / 'check_exact.py'], check=True)


if __name__ == '__main__':
    main()
