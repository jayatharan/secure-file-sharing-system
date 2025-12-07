# Secure File Sharing System

Small Flask app to upload files, store them encrypted at rest with AES-256-GCM, list encrypted files, and download them with on-the-fly decryption.

## Tech Stack
- Python 3
- Flask
- PyCryptodome (AES-GCM)
- Local filesystem storage

## Setup & Run
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## Security Overview
- Files are encrypted with AES-256-GCM using a 32-byte key.
- The key is generated on first run and stored in `secret.key` (do not commit).
- Encrypted files live in `encrypted_files/`; plaintext is never written to disk.

## How to Test
1. Start the app and upload a file.
2. Confirm `encrypted_files/<name>.enc` exists.
3. Download the file via the UI; the downloaded file should match the original.
