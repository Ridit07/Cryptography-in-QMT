// src/App.js

import React, { useState } from 'react';
import Register from './components/Register';
import Login from './components/Login';
import Chat from './components/Chat';

function App() {
    const [currentUser, setCurrentUser] = useState('');
    const [encryptionKey, setEncryptionKey] = useState('');

    return (
        <div className="App">
            <h1>Quantum Secure Chat</h1>
            {!currentUser ? (
                <div>
                    <Register />
                    <hr />
                    <Login setEncryptionKey={setEncryptionKey} setCurrentUser={setCurrentUser} />
                </div>
            ) : (
                <Chat currentUser={currentUser} encryptionKey={encryptionKey} />
            )}
        </div>
    );
}

export default App;
