# End-to-End Encrypted Chat Application

## Overview
A Django-based encrypted messaging application that implements end-to-end encryption using the Signal Protocol. Messages are encrypted client-side in the browser before transmission, ensuring the server never sees plaintext content.

## Tech Stack
- **Backend**: Django 5.2.7, Django Channels 4.3.1
- **Database**: SQLite (Django default)
- **WebSockets**: Django Channels with Redis
- **Authentication**: Django built-in authentication system
- **Encryption**: Signal Protocol JavaScript library (@signalapp/libsignal-client v0.53.0)
- **Frontend**: Django templates with vanilla JavaScript

## Project Structure
```
encrypted_chat/
├── encrypted_chat/          # Main project configuration
│   ├── settings.py         # Django settings with Channels config
│   ├── asgi.py            # ASGI configuration for WebSockets
│   └── urls.py            # Main URL routing
├── accounts/               # User authentication app
│   ├── views.py           # Registration and login views
│   ├── urls.py            # Auth-related URLs
│   └── templates/         # Login/register templates
├── chat/                   # Chat functionality app
│   ├── models.py          # Message, UserKey, PreKey, SignedPreKey models
│   ├── views.py           # Chat views and API endpoints
│   ├── consumers.py       # WebSocket consumer for real-time messaging
│   ├── routing.py         # WebSocket URL routing
│   ├── urls.py            # Chat-related URLs
│   └── templates/         # Chat interface templates
└── db.sqlite3             # SQLite database
```

## Key Features
1. **User Registration & Authentication**: Django's built-in auth system
2. **End-to-End Encryption**: Signal Protocol implementation
3. **Real-time Messaging**: WebSocket-based communication via Django Channels
4. **Key Management**: Automatic generation and storage of cryptographic keys
5. **Message History**: Encrypted messages stored on server, decrypted client-side

## Encryption Architecture
- **Identity Keys**: Long-term public/private key pairs stored in IndexedDB
- **PreKeys**: One-time keys for establishing sessions
- **Signed PreKeys**: Signed one-time keys for authentication
- **Session Keys**: Ephemeral keys rotated per message
- **Storage**: Keys stored client-side in IndexedDB, only public keys on server

## API Endpoints
- `/chat/api/upload-keys/` - Upload user's public keys
- `/chat/api/prekey-bundle/<username>/` - Fetch recipient's key bundle
- `/ws/chat/` - WebSocket endpoint for real-time messaging

## Security Features
- Client-side encryption/decryption only
- Server never sees plaintext messages
- Forward secrecy through session key rotation
- CSRF protection enabled
- Keys stored securely in IndexedDB

## Setup Instructions
1. Dependencies are pre-installed via uv
2. Migrations have been applied
3. Redis server runs automatically with the workflow
4. Server runs on port 5000

## Usage
1. Register a new account
2. Keys are automatically generated and uploaded
3. Select a user to chat with
4. Messages are encrypted before sending
5. Received messages are decrypted client-side

## Recent Changes (October 18, 2025)
- Initial project setup with Django and Django Channels
- Implemented Signal Protocol integration
- Created chat UI with real-time messaging
- Added CSRF cookie decorators for API endpoints
- Configured workflow to run Redis and Daphne server

## Known Limitations
- Single device per user (no multi-device sync)
- No group chat support yet
- No file/image encryption support yet
- Keys regenerated on browser cache clear
