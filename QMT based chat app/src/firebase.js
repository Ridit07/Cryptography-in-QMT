// src/firebase.js

import firebase from 'firebase/compat/app';
import 'firebase/compat/firestore';

const firebaseConfig = {
    apiKey: "AIzaSyAQ19tSioQPg6QETEhDWR8XyMIc5xDYmrk",
    authDomain: "qmtv1-17bce.firebaseapp.com",
    projectId: "qmtv1-17bce",
    storageBucket: "qmtv1-17bce.firebasestorage.app",
    messagingSenderId: "823187953714",
    appId: "1:823187953714:web:f5969f0d51e49e97ee442b",
    measurementId: "G-X4ML1BXDRT"
  };

// Initialize Firebase
firebase.initializeApp(firebaseConfig);

const db = firebase.firestore();

export { db };
