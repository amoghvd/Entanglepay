# Devpost submission draft

## Project name

EntanglePay Presence Shield

## Tagline

A stolen password should not move money from anywhere. EntanglePay needs a clean quantum key and the customer’s trusted place.

## Track

AI, Agentic Systems, Cybersecurity, and Dev Tools

## What it does

EntanglePay Presence Shield is a two-layer authorisation prototype for high-value banking transfers.

First, it runs an E91 entanglement-based key exchange through a Qiskit backend: real Bell-pair circuits in random bases on Qiskit Aer, with an optional IBM Quantum hardware path. It reconciles measurement bases, sifts matching results, sacrifices a sample to estimate QBER, and rejects the key if QBER is above 11%.

Second, it checks trusted-place presence. The device must be inside the customer’s registered geofence.

The demo has three outcomes: authorised at the trusted place, blocked from the wrong place, and blocked when a simulated eavesdropper raises QBER.

## How I built it

I built a browser front end with a Python FastAPI backend. The backend runs singlet Bell-pair circuits in Qiskit Aer, and can run on IBM Quantum hardware through qiskit-ibm-runtime when credentials are configured. It performs basis reconciliation, sifting, QBER estimation and key rejection, and the page labels which backend actually ran. The accepted key material is hashed with Web Crypto SHA-256 to create a key fingerprint and transaction signature for the mock transfer. The presence layer uses haversine distance against a trusted-place radius, with optional real browser geolocation for the current session only.

If the backend is not running, the page falls back to a clearly labelled browser simulation so judges can still run the demo instantly.

## Challenges I ran into

The hardest part was being honest about the physics. A browser cannot create true entanglement with a bank server, and entanglement alone does not authorise a payment. I had to model the full E91-style flow, including classical basis reconciliation and QBER checking, and label it clearly as a simulation.

Location was the second challenge. GPS can show that a device reports being in a place, but it cannot prove the account holder is present. I treated presence as one layer that would need a registered device or passkey in a real bank.

## What I learned

Quantum security is not magic key generation. The useful part is disturbance detection: eavesdropping changes the correlations, the error rate rises, and the system can refuse to use the key. Combining that with presence makes the authorisation story stronger than either layer alone.

## What is next

A real version would need quantum communication hardware or post-quantum cryptography, registered devices, passkeys, bank risk scoring, step-up verification, security audits and regulatory approval. The next prototype step is a server-side verifier and device-bound passkey approval for transfers outside the trusted place.

## Demo video script, under 3 minutes

1. 0:00 to 0:25: A stolen password or session should not be enough to move money from anywhere.
2. 0:25 to 1:05: Run the trusted-place scenario. Show sifted bits, low QBER, inside geofence, authorised.
3. 1:05 to 1:45: Run wrong place. The key is clean, but presence fails and the transfer is blocked.
4. 1:45 to 2:25: Run eavesdropper. QBER rises above 11%, the key is rejected and the transfer is blocked.
5. 2:25 to 2:55: Close honestly. This runs E91 circuits on Qiskit Aer or IBM hardware, with both qubits on the same simulator or chip, plus trusted-place presence. Real deployment needs QKD hardware or post-quantum cryptography, registered devices and bank controls.
