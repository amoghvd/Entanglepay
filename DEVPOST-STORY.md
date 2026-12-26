## Inspiration

December 2026 is the reason EntanglePay exists. This month alone, Indian banking has been hit again and again.

Between 14 and 17 December, fraudsters made 1,113 unauthorised transactions from corporate accounts at Bank of Maharashtra, moving about ₹92.54 crore to accounts at 57 banks, with maker checker and OTP controls reportedly tampered with. On 24 December, Bank of India disclosed a cyber incident in its app transaction flow with customer credentials suspected compromised, and paused online fund transfers. The same day, CSB Bank found unauthorised transactions in customer accounts and suspended some digital banking services. Days earlier, Indian Bank suspended internet banking for around one crore users, Punjab and Sind Bank reported an attempted cyber incident, and Kotak Mahindra Bank paused net banking, mobile banking and UPI after suspicious cloud activity. At least six Indian banks reported cyber incidents or attempts in December 2026 alone.

And AI is making it worse. CERT-In has warned about an AI assisted threat actor it calls Crafty Falcon, abusing payment and disbursement APIs to move money without authorisation, and India's cyber crime coordination centre has cautioned banks and fintech firms about AI driven attacks. In Italy, fraudsters used a fake WhatsApp message from a bank CEO and an AI cloned lawyer's voice to get Fideuram, part of Intesa Sanpaolo, to wire about €95 million. In Ludhiana this December, a 70 year old mother lost about ₹18.5 lakh after hearing an AI cloned voice of her son claiming he was in trouble.

Faces can be faked. Voices can be cloned from seconds of audio. Passwords and OTPs can be stolen. Approvals can be tampered with. So I asked one question: what check before money moves can an AI not copy?

EntanglePay is my answer. Two fresh proofs for every big transfer: a brand new quantum key that breaks if anyone is listening, and proof that you are actually in your trusted place. Someone stole your password? They still cannot take your money.

## What it does

EntanglePay checks two locks before money moves.

**Lock one: a fresh quantum key.** For every transfer, the customer side and the bank side share entangled pairs and measure them in random directions. Where their directions match, they get matching key bits. They sacrifice a small sample to check for errors. If someone was listening in, the errors jump, and the key is thrown away before any money moves.

**Lock two: your trusted place.** Even with a clean key, the transfer only goes through if the device is inside the place you registered, like your home. Right password, wrong place? Blocked.

Three outcomes, all live in the demo: trusted place and clean key, authorised. Wrong place, blocked. Someone listening, blocked.

## How I built it

- **Front end:** one fast web page, HTML, CSS and JavaScript, designed like a premium private bank, not a generic dashboard. It runs on phones too.
- **Quantum backend:** Python with FastAPI. It builds real entangled pair circuits in Qiskit and runs them on the Qiskit Aer simulator, or on real IBM Quantum hardware through qiskit-ibm-runtime when a token is configured. It ran on IBM's ibm_fez processor during development.
- **Fallback:** if the backend is off, the page runs a clearly labelled simulation in the browser, so anyone can try it instantly.
- **Presence check:** distance from the trusted place using the haversine formula, with optional real browser location for the current session only. Nothing is uploaded.
- **Explainer video:** made with Manim, plus an animated logo and GIF thumbnail.
- **Hosting and code:** GitHub for the public code, with the site ready to deploy as a static page plus the Python backend.

The page always labels what actually ran: IBM hardware, Qiskit simulator, or browser simulation. No pretending.

## The maths, simply

The entangled pair we use is the singlet state. The two sides always give opposite results when measured the same way:

$$|\psi^-\rangle = \frac{|01\rangle - |10\rangle}{\sqrt{2}}$$

After matching directions, we check a sample for errors. This error rate is called QBER:

$$\mathrm{QBER} = \frac{\text{errors in sample}}{\text{sample size}}$$

If QBER is above 11 percent, someone may have been listening, so the key is rejected:

$$\text{key accepted} \iff \mathrm{QBER} \le 0.11$$

Distance from the trusted place uses the haversine formula, where $R$ is Earth's radius and $\phi$, $\lambda$ are latitude and longitude:

$$d = 2R \arcsin\left(\sqrt{\sin^2\frac{\Delta\phi}{2} + \cos\phi_1\cos\phi_2\sin^2\frac{\Delta\lambda}{2}}\right)$$

Money moves only when both locks pass:

$$\text{authorised} \iff (\mathrm{QBER} \le 0.11)\ \land\ (d \le r)$$

where $r$ is the trusted place radius, 500 metres in the demo.

## Challenges

**Choosing the right quantum algorithm.** My first instinct was BB84, the famous one. But BB84 needs one side to prepare and send qubits, which fits a bank sending keys, not two sides creating a key together. E91 was the right choice for EntanglePay: a source creates entangled pairs, customer and bank each measure their half, and neither side controls the key alone. That one decision shaped the whole design, the circuits, and the security story. Picking the wrong protocol would have made the demo easier and the idea weaker.

**The singlet sign trap.** E91 uses the singlet state, which is anti correlated: when both sides measure in the same basis, they get opposite results, not the same result. My first sifting logic treated matching bits as correct, so a clean run looked like it had a huge error rate and the key kept getting rejected. The fix was one line with big meaning: flip the bank's raw bit before comparing. After that, clean QBER dropped to about 1 to 3 percent and the eavesdropper run jumped to about 24 to 28 percent, exactly the separation the demo needed.

**Making the eavesdropper real, not theatre.** It was easy to fake an eavesdropper by just adding random errors. I did not want that. Eve is built inside the circuit itself: she measures the bank's qubit mid circuit, resets it, and resends her own result. Because she guesses the basis, she destroys the entanglement on about half the pairs, and the QBER rises on its own from the physics. The 11 percent rejection line then does real work instead of decorating the screen.

**The 11 percent line and noise.** Real quantum hardware is noisy, so a clean run never has zero errors. Set the rejection line too low and honest customers get blocked. Set it too high and Eve slips through. I used the standard 11 percent QBER limit from quantum key distribution security proofs, added a small noise model on the simulator, and tested 200 runs to confirm no clean key was rejected and no eavesdropper key was accepted.

**Random bases versus IBM's equal shots rule.** E91 needs random basis choices, so my backend groups pairs by basis combination, and those groups naturally have unequal sizes like 268, 230 and 263. IBM Quantum rejected the job outright: every circuit in one job must use the same number of shots. The fix was to pad every group up to the largest shot count, run the job, then truncate the results back to the original group sizes so the randomness stays honest.

**The error that lied.** My first IBM hardware attempts failed with InvalidAccountError, which looks like a wrong API key. The key and instance were fine. The real cause was Python 3.9 with an old LibreSSL on my Mac, whose TLS handshake IBM rejects. Moving the backend to Python 3.12 fixed it, and a direct 256 shot test then ran successfully on ibm_fez, a real 156 qubit IBM processor.

**Honest fallback design.** Judges should never be fooled by my own demo. If IBM hardware is unavailable, the app falls back to the Qiskit Aer simulator, and if the backend is off, to a browser simulation, and the screen always labels which one actually ran. Building three engines that produce the same sifting, QBER and verdict logic, and keeping them in agreement through tests, took more care than the interface itself.

**Location without creeping people out.** Trusted place proof needs location, but asking judges for GPS permission is a bad first impression, and storing location would be worse. The demo uses a simulated trusted place by default, real browser geolocation only if the user chooses it, and nothing is uploaded. The distance check itself is the haversine formula, simple maths doing a serious job.

## What I learned

Quantum security is not magic. Its real power is simple: listening leaves marks. If someone touches the key, the errors show it, and the system can say no before money moves.

I also learned that one strong lock is not enough against AI powered attacks. A fresh key that cannot be copied, plus being in your trusted place, is a much harder story for an attacker to fake than a password alone.

## What is next

A real bank version would need quantum communication hardware or post quantum cryptography, registered devices, passkeys, risk checks, audits and regulatory approval. My next step is a server side verifier and passkey approval for transfers outside the trusted place, so travel does not lock you out of your own money.
