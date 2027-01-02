Reproducibility: extract into a fresh directory.
Python 3 standard library only.
Each .py writes its respective .json and prints concise stdout.
Run from the extraction directory, for example:
  python3 -I mock_orders.py
  python3 -I seventh_poles.py
  python3 -I currents.py
  python3 -I cascade_depth.py
  python3 -I geometry.py
  python3 -I roles_controls.py
  python3 -I orbit_star_control.py
design.md describes the main plan; followup_design.md records additional
controls, including one correction to an overly broad e-unit expectation.
No prior repository runs are reproduced in this bundle.
Check SHA256SUMS using sha256sum -c SHA256SUMS on Linux.
REPORT.md is the accompanying mathematical analysis and scope ledger.
