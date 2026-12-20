"""Check that an independently generated lane packet reaches the unchanged N02 consumer."""
import importlib.util
import io
import json
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
theory, script, packet_file = [Path(arg).resolve() for arg in sys.argv[1:]]
sys.argv = [str(script), str(theory)]
spec = importlib.util.spec_from_file_location("finite_n02_reference", script)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
source = json.loads(packet_file.read_text())
assert source["D"] == ref.DEGREE and source["K"] == ref.LAST
packet = [(m, tuple(lanes)) for m, lanes in enumerate(source["lanes"])]
decoded = ref.decode_packet(packet)
digest = sha256(json.dumps(packet, separators=(",", ":")).encode()).hexdigest()
expected_modes, expected_digest = ref.signed_packet()
assert decoded == expected_modes and digest == expected_digest
ref.signed_packet = lambda: (decoded, digest)
out = io.StringIO()
with redirect_stdout(out):
    ref.main()
receipt = json.loads(out.getvalue())
receipt["source_control"] = "independent corrected parity-crank product lanes"
print(json.dumps(receipt, indent=2))
