import os
t=os.environ.get("QISKIT_IBM_TOKEN","").strip()
i=os.environ.get("QISKIT_IBM_INSTANCE","").strip()
print("token set:", bool(t), "length:", len(t))
print("instance set:", bool(i), "starts crn:", i.startswith("crn:"), "length:", len(i))
from qiskit_ibm_runtime import QiskitRuntimeService
for label, kwargs in [("with instance", dict(instance=i or None)), ("without instance", dict())]:
    try:
        s=QiskitRuntimeService(channel="ibm_quantum_platform", token=t, **kwargs)
        print(label, "OK backends:", [b.name for b in s.backends()])
    except Exception as e:
        print(label, "FAIL", type(e).__name__, str(e)[:300])
