"""Recompute the three research results offline and compare to the recorded receipt."""

from hashlib import sha256
import json
from pathlib import Path

import census
import prime11
import prime3


def main():
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    folder = Path(__file__).resolve().parent
    receipt = json.loads((folder / "receipts.json").read_text())
    for name, expected in receipt["unchanged_helpers"].items():
        assert sha256((folder / name).read_bytes()).hexdigest() == expected, name
    for module in (prime11, prime3, census):
        actual = json.loads(json.dumps(module.main()))
        if actual != receipt["checks"][module.__name__]:
            raise AssertionError(f"{module.__name__} disagrees with receipts.json")
        print(f"{module.__name__} matched the recorded result", flush=True)


if __name__ == "__main__":
    main()
