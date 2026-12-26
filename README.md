# EntanglePay Presence Shield

A two-layer banking authorisation prototype built for GenHacks.

A high-value transfer is authorised only when both layers pass:

1. **E91 quantum key exchange on a Qiskit backend.** Real Bell-pair (singlet) circuits are measured in random Z/X bases, bases are reconciled, matching results are sifted, and a sample is sacrificed to estimate the quantum bit error rate (QBER). If QBER is above 11%, the key is rejected. The eavesdropper scenario is a real intercept-and-resend attack inside the circuit: Eve measures the bank's qubit mid-circuit and resends the state she found, which breaks the entanglement and shows up as QBER.
2. **Trusted-place presence.** The device must be inside the customer's registered geofence. A clean key from the wrong place is still blocked.

The page always labels which backend actually ran: **IBM Quantum hardware**, **Qiskit Aer simulator**, or **browser simulation** (fallback when the backend is not reachable).

## Demo scenarios

- **Trusted place:** clean key exchange and inside the geofence, so the transfer is authorised.
- **Wrong place:** clean key exchange but outside the geofence, so the transfer is blocked.
- **Eavesdropper:** intercept-and-resend disturbance raises QBER, the key is rejected, and the transfer is blocked.

## Run it

Backend (Qiskit Aer simulator by default, no account needed):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn backend:app --host 127.0.0.1 --port 8000
```

Then open <http://localhost:8000> in a browser. The backend serves the page and the `POST /api/e91` endpoint.

You can also open `index.html` directly as a file. If the backend is running on `localhost:8000` the page will still use it; if not, it falls back to the browser simulation and says so on screen.

Optional real-location mode uses the browser Geolocation API for the current session only. Nothing is uploaded.

## IBM Quantum hardware (optional)

The backend can run the same circuits on real IBM Quantum hardware through `qiskit-ibm-runtime`, on the least busy operational backend, capped at 1024 pairs per run to stay friendly to the free tier.

1. Create / sign in to an account at <https://quantum.cloud.ibm.com>.
2. Copy your **API key** from the dashboard (account menu / API tokens).
3. Copy your instance **CRN** from the Instances page.
4. Set them as environment variables in the terminal that starts the backend. Never put them in code, never commit them:

```bash
export QISKIT_IBM_TOKEN="your-api-key"
export QISKIT_IBM_INSTANCE="your-instance-crn"
# optional, only if your account uses a different channel:
# export QISKIT_IBM_CHANNEL="ibm_quantum_platform"
python -m uvicorn backend:app --host 127.0.0.1 --port 8000
```

5. On the page, tick **Use IBM Quantum hardware** and run a scenario.

Warnings: free-tier jobs sit in a queue and can take minutes, and real hardware noise can push QBER above the 11% threshold so the key gets rejected even with no eavesdropper. That is honest physics, not a bug. If hardware is unavailable for any reason, the backend falls back to the Aer simulator and the page labels the fallback explicitly.

## Tests

```bash
python test_backend.py   # Qiskit Aer: clean accepted, eavesdropper rejected, IBM fallback labelled
node test_simulation.mjs # browser simulation core
```

## Honest limits

Even on IBM Quantum hardware, both qubits sit on the same chip, and on the simulator both are simulated. This demonstrates E91-style key generation and geofenced authorisation; it is not entanglement distributed between a customer device and a bank, and it is not production quantum-secure banking.

Location also does not prove identity and GPS can be spoofed. A real bank would need quantum communication hardware or post-quantum cryptography, registered devices or passkeys, risk controls, security audits and regulatory approval.

## Tech

Python, FastAPI, Qiskit, Qiskit Aer, qiskit-ibm-runtime (optional), HTML, CSS, JavaScript, Web Crypto SHA-256, Geolocation API.
