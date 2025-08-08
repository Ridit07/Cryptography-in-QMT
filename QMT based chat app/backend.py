# app.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from cryptography.fernet import Fernet
import base64
from hashlib import sha256
import firebase_admin
from firebase_admin import credentials, firestore
import json

# Initialize Firebase Admin SDK
cred = credentials.Certificate('/Users/riditjain/Desktop/qmt/qmtv1-17bce-firebase-adminsdk-hnxyk-e2782a9212.json')  # Path to your Firebase admin SDK
firebase_admin.initialize_app(cred)
db = firestore.client()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Number of pulses for TF-QKD
n_pulses = 5  # Further reduced for stability

# Parameters for weak coherent states
alpha = 0.5

# Authentication function with deterministic behavior
def quantum_authenticate(auth_secret):
    backend = AerSimulator()
    measured_secret = []
    for bit in auth_secret:
        qc = QuantumCircuit(1, 1)
        if bit == 1:
            qc.x(0)  # Prepare |1> state if bit is 1
        # Removed the Hadamard gate to ensure deterministic measurement
        qc.measure(0, 0)
        transpiled_qc = transpile(qc, backend)
        result = backend.run(transpiled_qc, shots=100).result()
        counts = result.get_counts()
        # Deterministic: Since there's no superposition, take the measured bit
        measured_bit = int(max(counts, key=counts.get))
        measured_secret.append(measured_bit)
    return np.array(measured_secret)

# Function to generate shared key using TF-QKD-like process
def generate_shared_key():
    backend = AerSimulator()
    # For simplicity, using random phases
    alice_phases = np.random.uniform(0, 2 * np.pi, n_pulses)
    bob_phases = np.random.uniform(0, 2 * np.pi, n_pulses)
    matching_bits = []
    for i in range(n_pulses):
        qc = QuantumCircuit(2, 2)
        # Using rotation gates instead of the generic u gate for clarity
        qc.ry(2 * alpha, 0)  # Alice's pulse
        qc.ry(2 * alpha, 1)  # Bob's pulse
        qc.rz(alice_phases[i], 0)
        qc.rz(bob_phases[i], 1)
        qc.h(0)
        qc.h(1)
        qc.measure([0, 1], [0, 1])
        transpiled_qc = transpile(qc, backend)
        result = backend.run(transpiled_qc, shots=1).result()
        counts = result.get_counts()
        outcome = list(counts.keys())[0]
        alice_bit, bob_bit = int(outcome[1]), int(outcome[0])
        if alice_bit == bob_bit:
            matching_bits.append(alice_bit)
    shared_key = ''.join(map(str, matching_bits))
    return shared_key

# Function to create Fernet key from shared key
def create_fernet_key(shared_key):
    # Convert shared key binary string to bytes
    key_bytes = int(shared_key, 2).to_bytes((len(shared_key) + 7) // 8, byteorder='big')
    # Use SHA-256 to hash the key_bytes to ensure it's 32 bytes
    hashed_key = sha256(key_bytes).digest()
    encoded_key = base64.urlsafe_b64encode(hashed_key)
    return encoded_key

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    user_id = data.get('user_id')
    password = data.get('password')

    if not user_id or not password:
        return jsonify({'message': 'User ID and password are required.'}), 400

    user_ref = db.collection('users').document(user_id)
    if user_ref.get().exists:
        return jsonify({'message': 'User already exists.'}), 400

    # Generate authentication secret
    auth_secret_length = 3
    np.random.seed(42)  # For reproducibility
    auth_secret = np.random.randint(2, size=auth_secret_length)
    measured_secret = quantum_authenticate(auth_secret)

    # Generate shared key
    shared_key = generate_shared_key()
    encryption_key = create_fernet_key(shared_key)

    # Store user data in Firestore
    user_ref.set({
        'password': password,  # Note: In production, always hash passwords!
        'auth_secret': auth_secret.tolist(),
        'measured_secret': measured_secret.tolist(),
        'encryption_key': encryption_key.decode()
    })

    return jsonify({'message': 'User registered successfully.'}), 200

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user_id = data.get('user_id')
    password = data.get('password')

    if not user_id or not password:
        return jsonify({'message': 'User ID and password are required.'}), 400

    user_ref = db.collection('users').document(user_id)
    user_doc = user_ref.get()
    if not user_doc.exists:
        return jsonify({'message': 'User does not exist.'}), 400

    user_data = user_doc.to_dict()
    if user_data['password'] != password:
        return jsonify({'message': 'Incorrect password.'}), 400

    # Perform quantum authentication
    auth_secret = np.array(user_data['auth_secret'])
    measured_secret = quantum_authenticate(auth_secret)

    if not np.array_equal(measured_secret, np.array(user_data['measured_secret'])):
        return jsonify({'message': 'Authentication failed! Possible impersonation detected.'}), 400

    return jsonify({'message': 'Authentication successful!', 'encryption_key': user_data['encryption_key']}), 200

@app.route('/send_message', methods=['POST'])
def send_message():
    data = request.get_json()
    sender_id = data.get('sender_id')
    receiver_id = data.get('receiver_id')
    encrypted_message = data.get('encrypted_message')

    if not sender_id or not receiver_id or not encrypted_message:
        return jsonify({'message': 'Sender ID, receiver ID, and message are required.'}), 400

    # Store message in Firestore under chat between sender and receiver
    chat_id = f"{sender_id}_{receiver_id}" if sender_id < receiver_id else f"{receiver_id}_{sender_id}"
    chat_ref = db.collection('chats').document(chat_id)
    messages_ref = chat_ref.collection('messages')
    messages_ref.add({
        'sender': sender_id,
        'message': encrypted_message,
        'timestamp': firestore.SERVER_TIMESTAMP  # Ensure messages are ordered
    })

    return jsonify({'message': 'Message sent successfully.'}), 200

@app.route('/get_messages', methods=['GET'])
def get_messages():
    sender_id = request.args.get('sender_id')
    receiver_id = request.args.get('receiver_id')

    if not sender_id or not receiver_id:
        return jsonify({'message': 'Sender ID and receiver ID are required.'}), 400

    # Retrieve messages from Firestore
    chat_id = f"{sender_id}_{receiver_id}" if sender_id < receiver_id else f"{receiver_id}_{sender_id}"
    chat_ref = db.collection('chats').document(chat_id)
    messages_ref = chat_ref.collection('messages').order_by('timestamp')  # Ensure messages are ordered
    messages = messages_ref.stream()

    message_list = []
    for msg in messages:
        message_data = msg.to_dict()
        message_list.append({
            'sender': message_data['sender'],
            'message': message_data['message']
        })

    return jsonify({'messages': message_list}), 200

@app.route('/get_shared_key', methods=['POST'])
def get_shared_key():
    data = request.get_json()
    user1 = data.get('user1')
    user2 = data.get('user2')

    if not user1 or not user2:
        return jsonify({'message': 'Both user1 and user2 are required.'}), 400

    # Sort user IDs to have a consistent chat ID
    chat_id = f"{user1}_{user2}" if user1 < user2 else f"{user2}_{user1}"

    chat_ref = db.collection('chats').document(chat_id)
    chat_doc = chat_ref.get()
    if not chat_doc.exists:
        # Create the chat document
        chat_ref.set({'shared_key': None})

    chat_data = chat_doc.to_dict()
    shared_key = chat_data.get('shared_key')

    if not shared_key:
        # Fetch both users' encryption keys
        user1_ref = db.collection('users').document(user1)
        user2_ref = db.collection('users').document(user2)
        user1_doc = user1_ref.get()
        user2_doc = user2_ref.get()

        if not user1_doc.exists or not user2_doc.exists:
            return jsonify({'message': 'One or both users do not exist.'}), 400

        user1_data = user1_doc.to_dict()
        user2_data = user2_doc.to_dict()

        # Generate shared key (for simulation, concatenate and hash)
        combined_keys = user1_data['encryption_key'] + user2_data['encryption_key']
        shared_key = base64.urlsafe_b64encode(sha256(combined_keys.encode()).digest()).decode()

        # Update chat document with shared key
        chat_ref.update({'shared_key': shared_key})

    return jsonify({'shared_key': shared_key}), 200

if __name__ == '__main__':
    app.run(debug=True)
