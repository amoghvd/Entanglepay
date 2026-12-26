"""EntanglePay Presence Shield - Qiskit E91 backend.

Runs real Bell-pair (singlet) circuits measured in random Z/X bases:
  * default: Qiskit Aer simulator with a small noise model
  * optional: IBM Quantum hardware via qiskit-ibm-runtime, only when the
    QISKIT_IBM_TOKEN environment variable is set and the caller asks for it

Honest limit: both qubits live on the same simulator / same quantum chip.
This demonstrates E91-style key generation, basis reconciliation, sifting
and QBER estimation. It is NOT entanglement distributed between a customer
device and a bank, and it is not production banking security.

Secrets are read from environment variables only and are never logged,
returned, or written to disk:
  QISKIT_IBM_TOKEN     IBM Quantum API key
  QISKIT_IBM_INSTANCE  instance CRN (optional)
  QISKIT_IBM_CHANNEL   channel name (optional, default ibm_quantum_platform)
"""

from __future__ import annotations

import hashlib
import os
import random
from collections import Counter
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from qiskit import QuantumCircuit

QBER_THRESHOLD = 0.11
MAX_PAIRS = 4096
MAX_HARDWARE_PAIRS = 1024  # free-tier friendly shot budget
HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- circuits
def e91_circuit(alice_basis: int, bank_basis: int,
                eve_basis: int | None = None) -> QuantumCircuit:
    """One singlet pair measured by Alice (q0) and the bank (q1).

    Basis 0 = Z (measure directly), basis 1 = X (Hadamard, then measure).
    Classical bits: c0 = Alice, c1 = bank, c2 = Eve (only when present).

    Eavesdropper mode is a real intercept-resend attack inside the circuit:
    Eve measures the bank's qubit in her own random basis mid-circuit,
    resets it, and resends the eigenstate she found. That breaks the
    entanglement and shows up as QBER after sifting.
    """
    qc = QuantumCircuit(2, 3)
    # Singlet |psi-> = (|01> - |10>) / sqrt(2): same-basis outcomes are
    # anti-correlated, so the bank flips its raw bit to share Alice's bit.
    qc.h(0)
    qc.cx(0, 1)
    qc.x(1)
    qc.z(1)
    if eve_basis is not None:
        if eve_basis == 1:
            qc.h(1)
        qc.measure(1, 2)          # Eve intercepts and measures
        qc.reset(1)               # ...and resends what she measured
        with qc.if_test((qc.clbits[2], 1)):
            qc.x(1)
        if eve_basis == 1:
            qc.h(1)               # resent in Eve's basis, not the bank's
    if alice_basis == 1:
        qc.h(0)
    if bank_basis == 1:
        qc.h(1)
    qc.measure(0, 0)
    qc.measure(1, 1)
    return qc


def _plan(pairs: int, eavesdropper: bool, rng: random.Random):
    """Random basis choices, grouped so each distinct circuit runs once
    with many shots instead of one circuit per pair."""
    choices = []
    for _ in range(pairs):
        choices.append((rng.randint(0, 1), rng.randint(0, 1),
                        rng.randint(0, 1) if eavesdropper else None))
    groups: dict[tuple, int] = Counter(choices)
    return choices, groups


def _run_aer(groups: dict[tuple, int], seed: int | None):
    from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error
    from qiskit_aer.primitives import SamplerV2

    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(depolarizing_error(0.005, 1), ["h", "x", "z"])
    noise.add_all_qubit_quantum_error(depolarizing_error(0.01, 2), ["cx"])
    noise.add_all_qubit_readout_error(
        ReadoutError([[0.998, 0.002], [0.002, 0.998]]))
    sampler = SamplerV2(seed=seed,
                        options={"backend_options": {"noise_model": noise}})
    pubs = [(e91_circuit(a, b, e), None, shots)
            for (a, b, e), shots in groups.items()]
    result = sampler.run(pubs).result()
    return {combo: res.data.c.get_bitstrings()
            for combo, res in zip(groups.keys(), result)}


def _run_ibm(groups: dict[tuple, int]):
    """Run on the least busy real IBM Quantum backend. Raises on any
    problem so the caller can fall back to Aer with an explicit label."""
    from qiskit import transpile
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

    token = os.environ.get("QISKIT_IBM_TOKEN", "").strip()
    if not token:
        raise RuntimeError("QISKIT_IBM_TOKEN is not set")
    service = QiskitRuntimeService(
        channel=os.environ.get("QISKIT_IBM_CHANNEL", "ibm_quantum_platform"),
        token=token,
        instance=os.environ.get("QISKIT_IBM_INSTANCE") or None,
    )
    backend = service.least_busy(simulator=False, operational=True,
                                 min_num_qubits=2)
    circuits = [e91_circuit(a, b, e) for (a, b, e) in groups.keys()]
    isa = transpile(circuits, backend=backend, optimization_level=1)
    sampler = SamplerV2(mode=backend)
    # IBM requires every pub in one job to use the same shot count, so
    # pad each group up to the largest and truncate back afterwards.
    shots_each = max(groups.values())
    pubs = [(qc, None, shots_each) for qc in isa]
    job = sampler.run(pubs)
    result = job.result(timeout=180)
    outcomes = {combo: res.data.c.get_bitstrings()[:shots]
                for (combo, shots), res in zip(groups.items(), result)}
    return outcomes, backend.name


# ------------------------------------------------------------------- core
def run_e91(pairs: int = 1024, eavesdropper: bool = False,
            prefer_hardware: bool = False, seed: int | None = None) -> dict:
    pairs = max(64, min(int(pairs), MAX_PAIRS))
    rng = random.Random(seed)
    backend_label = "Qiskit Aer simulator"
    backend_name = "aer_simulator (noise model)"
    note = None

    if prefer_hardware:
        pairs = min(pairs, MAX_HARDWARE_PAIRS)
    choices, groups = _plan(pairs, eavesdropper, rng)

    outcomes = None
    if prefer_hardware:
        try:
            outcomes, hw_name = _run_ibm(groups)
            backend_label = "IBM Quantum hardware"
            backend_name = hw_name
        except Exception as exc:  # queue, auth, dynamic-circuit limits...
            note = (f"IBM hardware unavailable ({type(exc).__name__}: "
                    f"{str(exc)[:180]}); fell back to Qiskit Aer simulator.")
            outcomes = None
    if outcomes is None:
        outcomes = _run_aer(groups, seed)

    # Reassemble per-pair records in the original random-basis order.
    pools = {combo: list(bits) for combo, bits in outcomes.items()}
    records, sifted = [], []
    outcome_counts: Counter = Counter()
    for i, (a_basis, b_basis, eve_basis) in enumerate(choices):
        bitstring = pools[(a_basis, b_basis, eve_basis)].pop()
        outcome_counts[bitstring] += 1
        alice_bit = int(bitstring[-1])   # c0
        bank_raw = int(bitstring[-2])    # c1
        bank_bit = 1 - bank_raw          # singlet anti-correlation flip
        is_sifted = a_basis == b_basis
        error = bool(is_sifted and alice_bit != bank_bit)
        records.append({"index": i, "aliceBasis": a_basis, "bankBasis": b_basis,
                        "aliceBit": alice_bit, "bankRawBit": bank_raw,
                        "bankBit": bank_bit, "sifted": is_sifted,
                        "error": error})
        if is_sifted:
            sifted.append(records[-1])

    sample_size = min(512, len(sifted) // 3)
    sample, key_records = sifted[:sample_size], sifted[sample_size:]
    sample_errors = sum(1 for r in sample if r["error"])
    qber = sample_errors / sample_size if sample_size else 1.0
    key_bits = "".join(str(r["aliceBit"]) for r in key_records)
    accepted = qber <= QBER_THRESHOLD and len(key_bits) >= 128
    return {
        "pairs": pairs,
        "eavesdropper": eavesdropper,
        "backend": backend_label,
        "backendName": backend_name,
        "note": note,
        "siftedCount": len(sifted),
        "sampleSize": sample_size,
        "sampleErrors": sample_errors,
        "qber": round(qber, 4),
        "threshold": QBER_THRESHOLD,
        "keyAccepted": accepted,
        "keyLength": len(key_bits),
        "keyFingerprint": hashlib.sha256(key_bits.encode()).hexdigest(),
        "counts": dict(outcome_counts),
        "records": [{"sifted": r["sifted"], "error": r["error"]}
                    for r in records[:64]],
        "disclaimer": ("Both qubits are on the same simulator/chip. This is "
                       "an E91 demonstration, not customer-to-bank "
                       "entanglement or production banking security."),
    }


# -------------------------------------------------------------------- API
app = FastAPI(title="EntanglePay Presence Shield - Qiskit E91 backend")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


class E91Request(BaseModel):
    pairs: int = Field(default=1024, ge=64, le=MAX_PAIRS)
    eavesdropper: bool = False
    prefer_hardware: bool = False


@app.get("/api/health")
def health():
    return {"ok": True, "ibmConfigured": bool(os.environ.get("QISKIT_IBM_TOKEN"))}


@app.post("/api/e91")
def e91(req: E91Request):
    return run_e91(pairs=req.pairs, eavesdropper=req.eavesdropper,
                   prefer_hardware=req.prefer_hardware)


@app.get("/")
def index():
    return FileResponse(HERE / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
