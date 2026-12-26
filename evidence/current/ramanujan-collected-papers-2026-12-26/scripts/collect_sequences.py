"""Collect every integer sequence the per-paper modules expose (SEQUENCES), n = 0..min(N, CAP)-1.
Values are exact Python ints (stored as decimal strings). A per-sequence time limit stops slow generators;
the values computed before the limit are kept and the cut is recorded. No floats are produced or accepted."""
import sys, os, json, signal, importlib, time
ROOT = sys.argv[1]; CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 600; LIMIT = 25
sys.path.insert(0, os.path.join(ROOT, "algorithms"))
class Out(Exception): pass
def _alarm(*a): raise Out()
signal.signal(signal.SIGALRM, _alarm)
mods = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "algorithms")) if f.endswith(".py") and not f.startswith("_"))
res = {}
for m in mods:
    try:
        mod = importlib.import_module(m)
    except Exception as e:
        print("IMPORT FAIL", m, repr(e)); continue
    for sid, (fn, N) in getattr(mod, "SEQUENCES", {}).items():
        N = min(int(N), CAP); vals = []; note = "complete"; t0 = time.time()
        signal.alarm(LIMIT)
        try:
            for n in range(N):
                v = fn(n)
                if isinstance(v, bool) or not isinstance(v, int):
                    note = f"non-integer value at n={n}: {type(v).__name__}"; break
                vals.append(v)
        except Out:
            note = f"time limit {LIMIT}s at n={len(vals)}"
        except Exception as e:
            note = f"error at n={len(vals)}: {e!r}"[:200]
        finally:
            signal.alarm(0)
        res[sid] = dict(module=m, requested=N, got=len(vals), note=note, values=[str(v) for v in vals])
        print(f"{sid[:60]:60s} {len(vals):5d}/{N:<5d} {note[:50]}", flush=True)
json.dump(res, open(os.path.join(ROOT, "outputs", "sequences.json"), "w"))
print("sequences:", len(res), "with >= 30 values:", sum(1 for r in res.values() if r["got"] >= 30))
