"""Supporting Bell-pair circuit for EntanglePay Presence Shield.

The live GenHacks demo simulates E91-style key generation in JavaScript so it
runs instantly in a browser. This optional script shows the entangled pair
circuit behind that simulation. It does not create entanglement between a
customer and a bank.
"""

from qiskit import QuantumCircuit


def bell_pair_circuit() -> QuantumCircuit:
    """Return a two-qubit singlet-style Bell pair circuit with measurement."""
    circuit = QuantumCircuit(2, 2)
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.x(1)
    circuit.z(1)
    circuit.measure([0, 1], [0, 1])
    return circuit


if __name__ == "__main__":
    print(bell_pair_circuit().draw())
    print("Same-basis singlet outcomes are anti-correlated.")
    print("E91 adds basis reconciliation, sifting and QBER estimation.")
