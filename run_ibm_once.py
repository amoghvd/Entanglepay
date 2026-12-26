import traceback
from backend import _run_ibm
try:
    outcomes, name = _run_ibm({("Z", "Z", None): 128, ("X", "X", None): 128})
    print("IBM OK", name, {k: len(v) for k, v in outcomes.items()})
except Exception:
    traceback.print_exc()
