// src/components/Chat.js

import React, { useState, useEffect } from 'react';
import { db } from '../firebase';
import CryptoJS from 'crypto-js';
import axios from 'axios';

function Chat({ currentUser, encryptionKey }) {
    const [inputFriendId, setInputFriendId] = useState(''); // Separate state for input
    const [friendId, setFriendId] = useState('');
    const [message, setMessage] = useState('');
    const [chatMessages, setChatMessages] = useState([]);
    const [sharedKey, setSharedKey] = useState('');

    useEffect(() => {
        if (encryptionKey) {
            // Initially set if needed
        }
    }, [encryptionKey]);

    const handleAddFriend = async (e) => {
        e.preventDefault();
        const trimmedFriendId = inputFriendId.trim();
        if (trimmedFriendId === '') {
            alert('Please enter a valid User ID.');
            return;
        }
        setFriendId(trimmedFriendId);
        setInputFriendId('');

        try {
            // Fetch the shared key from the backend
            const response = await axios.post('http://localhost:5000/get_shared_key', {
                user1: currentUser,
                user2: trimmedFriendId
            });

            setSharedKey(response.data.shared_key);
        } catch (error) {
            console.error('Error fetching shared key:', error);
            alert('Failed to establish secure communication with the friend.');
        }
    };

    useEffect(() => {
        if (friendId && sharedKey) {
            // Listen for real-time updates in the chat
            const chatId = currentUser < friendId ? `${currentUser}_${friendId}` : `${friendId}_${currentUser}`;
            const unsubscribe = db.collection('chats').doc(chatId).collection('messages')
                .orderBy('timestamp') // Ensure messages are ordered
                .onSnapshot((snapshot) => {
                    const msgs = [];
                    snapshot.forEach((doc) => {
                        msgs.push(doc.data());
                    });
                    setChatMessages(msgs);
                });
            return () => unsubscribe();
        }
    }, [friendId, sharedKey, currentUser]);

    const handleSendMessage = async (e) => {
        e.preventDefault();
        if (!message) return;
        if (!sharedKey) {
            alert('Shared key not established.');
            return;
        }

        try {
            // Encrypt the message using the shared key
            const key = CryptoJS.enc.Base64.parse(sharedKey);
            const cipher = CryptoJS.AES.encrypt(message, key, {
                mode: CryptoJS.mode.ECB,
                padding: CryptoJS.pad.Pkcs7
            }).toString();

            // Send encrypted message to backend
            await axios.post('http://localhost:5000/send_message', {
                sender_id: currentUser,
                receiver_id: friendId,
                encrypted_message: cipher
            });
            setMessage('');
        } catch (error) {
            console.error('Error sending message:', error);
            alert('Failed to send the message.');
        }
    };

    const decryptMessage = (encryptedMsg) => {
        try {
            const key = CryptoJS.enc.Base64.parse(sharedKey);
            const bytes = CryptoJS.AES.decrypt(encryptedMsg, key, {
                mode: CryptoJS.mode.ECB,
                padding: CryptoJS.pad.Pkcs7
            });
            const originalText = bytes.toString(CryptoJS.enc.Utf8);
            return originalText;
        } catch (error) {
            console.error('Error decrypting message:', error);
            return 'Decryption failed.';
        }
    };

    return (
        <div>
            <h2>Chat</h2>
            {!friendId ? (
                <form onSubmit={handleAddFriend}>
                    <input 
                        type="text" 
                        placeholder="Enter Friend's User ID" 
                        value={inputFriendId} 
                        onChange={(e) => setInputFriendId(e.target.value)} 
                        required 
                    />
                    <br />
                    <button type="submit">Add Friend</button>
                </form>
            ) : (
                <div>
                    <h3>Chat with {friendId}</h3>
                    <div style={{ border: '1px solid black', height: '300px', overflowY: 'scroll', padding: '10px' }}>
                        {chatMessages.map((msg, index) => (
                            <p key={index}>
                                <strong>{msg.sender}:</strong> {decryptMessage(msg.message)}
                            </p>
                        ))}
                    </div>
                    <form onSubmit={handleSendMessage}>
                        <input 
                            type="text" 
                            placeholder="Type your message" 
                            value={message} 
                            onChange={(e) => setMessage(e.target.value)} 
                            required 
                        />
                        <br />
                        <button type="submit">Send</button>
                    </form>
                </div>
            )}
        </div>
    );
}

export default Chat;
