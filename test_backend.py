"""Backend tests: run with the quantum venv python test_backend.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend import run_e91  # noqa: E402


def main():
    clean = run_e91(pairs=2048, eavesdropper=False, seed=7)
    print("clean :", {k: clean[k] for k in
                      ("backend", "pairs", "siftedCount", "sampleSize",
                       "sampleErrors", "qber", "keyAccepted", "keyLength")})
    assert clean["backend"] == "Qiskit Aer simulator"
    assert 800 < clean["siftedCount"] < 1250, clean["siftedCount"]
    assert clean["qber"] <= 0.11, clean["qber"]
    assert clean["keyAccepted"] is True
    assert len(clean["keyFingerprint"]) == 64

    eve = run_e91(pairs=2048, eavesdropper=True, seed=7)
    print("eve   :", {k: eve[k] for k in
                      ("backend", "pairs", "siftedCount", "sampleSize",
                       "sampleErrors", "qber", "keyAccepted", "keyLength")})
    assert eve["qber"] > 0.11, eve["qber"]
    assert eve["keyAccepted"] is False

    # Hardware requested without a token must fall back to Aer, labelled.
    os.environ.pop("QISKIT_IBM_TOKEN", None)
    fallback = run_e91(pairs=512, prefer_hardware=True, seed=3)
    print("fallback:", fallback["backend"], "|", fallback["note"])
    assert fallback["backend"] == "Qiskit Aer simulator"
    assert fallback["note"] and "fell back" in fallback["note"]

    print("ALL BACKEND TESTS PASSED")


if __name__ == "__main__":
    main()
