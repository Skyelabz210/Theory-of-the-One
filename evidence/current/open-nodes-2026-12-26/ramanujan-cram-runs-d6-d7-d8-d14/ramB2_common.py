"""ramB2_common.py -- helpers shared by the second-pass cells of ramB.  Integers only: no float is made, printed or compared.
Usage: exec(compile(open('ramB2_common.py').read(), 'ramB2_common.py', 'exec'), globals())  inside a script run from /home/claude/results/ .
  ms_since(t0)           whole milliseconds since t0 = time.perf_counter_ns()
  utc_stamp()            'YYYY-MM-DD HH:MM:SS UTC' from time.time_ns()
  load_harness(extra)    exec ramB's copy of the harness files (/home/claude/agents/ramB/h/) into one namespace, then the files in `extra`
  setup_and_controls()   contract file hash, the four negative controls (before any data) and the setup lines (primary, sisters, extension, star pair)
"""
import os, time, json, hashlib
from math import gcd

HARNESS = '/home/claude/agents/ramB/h'
HFILES = ('cram_ramanujan.py', 'tests_core.py', 'tests_wide.py', 'tests_more.py', 'd1_paper18_part1.py', 'd1_paper18_part2.py',
          'd1_paper21.py', 'd1_squares_chain.py', 'd1_squares_transduce.py')


def ms_since(t0):
    return (time.perf_counter_ns() - t0) // 1000000


def utc_stamp():
    t = time.gmtime(time.time_ns() // 1000000000)
    return '%04d-%02d-%02d %02d:%02d:%02d UTC' % (t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec)


def load_harness(extra=()):
    G = {'__name__': 'ramB2_harness'}
    for f in HFILES:
        exec(compile(open(f'{HARNESS}/{f}').read(), f, 'exec'), G)
    for f in extra:
        exec(compile(open(f).read(), os.path.basename(f), 'exec'), G)
    return G


def setup_and_controls(G, B, log):
    contract = os.path.join(G['REPO'], 'AGENTS.md')
    log('contract file %s  sha256 %s' % (contract, hashlib.sha256(open(contract, 'rb').read()).hexdigest()))
    log('contract controls (mandatory, before any data): ' + json.dumps(B.controls()))
    S6, M, EXT, SIS, ADJ, LOW, R1 = G['S6'], G['M'], G['EXT'], G['SIS'], G['ADJ'], G['LOW'], G['RUNG1']
    log('setup: primary S6 = %s, M = %d, unbroken; extension lanes (declared, d = gcd(M, A) = 1) %s; star pair %d and its other orientation %d; first lift P_1 = %d with %d, %d'
        % (S6, M, EXT, ADJ, LOW, R1[0], R1[1], R1[2]))
    for a in SIS:
        d = gcd(M, a)
        log('  sister %d: d = gcd(M, A) = %d, guards lane %d, carries the outside lane %d' % (a, d, d, a // d))
    log('  coverage of the six lanes by the six sisters: %s' % sorted(gcd(M, a) for a in SIS))
    log('  each written state is its own source (source = the ledger id of the test, event = the address); K derived at each read by State.boundary_X(), none stored or carried; '
        'declared dependent registers: the outside primes 17, 19 (extension trays), 23, 29, 31, 37 (carried by sisters 115, 203, 341, 481); the lifted trays (P_t, P_t + 1, P_t - 1) each run on their own modulus')
