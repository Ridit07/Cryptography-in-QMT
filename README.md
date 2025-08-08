# QMT — Quantum Cryptography Playground (BB84, BBM92, TF-QKD)

A hands-on repo based on our end-sem project: building a **quantum-safe messaging demo** that combines **QKD protocols** (BB84, BBM92, TF-QKD) with **classical crypto** (AES/RSA), plus a simple **React chat UI** and a **Flask/Firebase** backend. The goal: show end-to-end key generation, auth, and text/image encryption—without requiring the user to know quantum mechanics.

---

## 📝 Short Description
We simulate QKD to generate shared keys (detecting eavesdropping by design), then use those keys for symmetric encryption of **messages** and **images**. A React chatbot guides the flow; the backend runs **FastAPI/Flask + Qiskit** for the protocol logic and stores auth/metadata in **Firebase Firestore**.

---

## 🔍 What’s Inside

- **Protocols implemented**
  - **BB84** (prepare-and-measure) — text + image encryption workflow.
  - **BBM92** (entanglement-based) — key exchange via correlated measurements.
  - **TF-QKD** (twin-field) — long-distance-friendly variant with a middle measurement node; also used with auth + image encryption.
- **Classical crypto**
  - **AES/Fernet** for payload encryption; **RSA** and **digital signatures/SSL/TLS** for channel hardening & integrity.
- **Apps**
  - **Frontend**: React chatbot that walks the user through key-gen, encrypt/decrypt, and checks.
  - **Backend**: FastAPI/Flask service that runs QKD circuits (Qiskit), derives keys, and talks to Firebase.

---

## 🧠 How It Works (High-Level)

1. **Key setup**
   - Pick random bases/angles (BB84/BBM92) or phases (TF-QKD); prepare qubits / weak coherent states.  
   - Send/measure; keep only the **matching settings** to build a raw key; run **verification** to detect eavesdropping.
2. **Key to cipher key**
   - Hash/derive the shared bits (e.g., **SHA-256 → 32-byte** key) for **AES/Fernet**.
3. **Encrypt data**
   - **Text**: XOR/AES with the shared key; **Image**: grayscale/flatten → XOR or Base64 + AES; send over public channel.
4. **Decrypt & verify**
   - Receiver uses the same shared key to restore plaintext/image; optional signatures/SSL/TLS for integrity.

**Why TF-QKD?** Extends feasible distance via interference at an untrusted middle node, improving practicality beyond basic BB84/BBM92 for longer links (with precise measurements).

---

## 🧪 Results (from the report)

- End-to-end demos for **BB84/BBM92/TF-QKD** with working **text & image** encryption flows and security checks (basis/phase matching + discard).  
- Simulations/circuits show **entanglement-based** keygen, **weak coherent state** interference, and full **auth → keygen → encrypt/decrypt** paths.

> Figures referenced in the report: BB84/TF-QKD circuits, shared key derivation, image encryption examples, and chatbot UI snapshots.

---

## 🧰 Tech Stack

- **Quantum**: Qiskit, AerSimulator.  
- **Backend**: Python, Flask/FastAPI.  
- **Frontend**: React.js.  
- **DB**: Firebase Firestore.  
- **Crypto**: AES/Fernet, RSA, TLS, signatures.


---

## ▶️ Usage (Demo Flow)

1. **Register/Login** in the web UI  
   Firestore stores the user profile and a quantum auth secret.

2. **Pick a protocol**  
   Choose **BB84**, **BBM92**, or **TF-QKD**.

3. **Run key generation**  
   The UI triggers the backend to simulate, reconcile, and verify the shared key.

4. **Encrypt**
   - **Text**: AES/Fernet encryption (client/server workflow).
   - **Image**: Grayscale/flatten → XOR or Base64 + AES (TF-QKD demo).

5. **Send/Receive**  
   Encrypted messages/files are stored in Firestore; the receiver decrypts locally.

---

## 🔐 Security Notes

- **Eavesdrop detection** is built in: high error rates or mismatched bases/phases → abort & restart.
- **TF-QKD relay risks**: the middle node is untrusted; protocol still resists passive attacks but requires careful measurement integrity.
- **Classical hardening**: use TLS, digital signatures, and proper key derivation to close implementation gaps.

