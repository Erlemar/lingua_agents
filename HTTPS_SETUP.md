# HTTPS Setup Guide for LinguaAgents

## Why HTTPS?

Modern browsers require a **secure connection (HTTPS)** to access the microphone for privacy and security reasons. Without HTTPS, the pronunciation/shadowing features won't work.

## Quick Setup (3 Commands)

```bash
# 1. Install cryptography library (if not already installed)
pip install cryptography

# 2. Generate SSL certificates (one-time setup)
python generate_cert.py

# 3. Run the server with HTTPS
python run_https.py
```

Then open: **https://localhost:8000**

## What Happens

### Step 1: Install Cryptography
The `cryptography` library is needed to generate SSL certificates. This is a one-time installation.

### Step 2: Generate Certificates
Running `generate_cert.py` creates two files:
- `cert.key` - Private key (keep this secure!)
- `cert.pem` - Public certificate

These files enable HTTPS for local development. They're automatically added to `.gitignore` so they won't be committed to version control.

### Step 3: Run with HTTPS
The `run_https.py` script starts the FastAPI server with SSL enabled.

## Browser Security Warning

When you first visit `https://localhost:8000`, your browser will show a security warning:

```
Your connection is not private
NET::ERR_CERT_AUTHORITY_INVALID
```

**This is expected and safe!** Here's why:
- The certificate is "self-signed" (not from a trusted certificate authority)
- For local development, this is completely fine
- Your data never leaves your computer

### How to Proceed

**Chrome/Edge:**
1. Click "Advanced"
2. Click "Proceed to localhost (unsafe)"

**Firefox:**
1. Click "Advanced"
2. Click "Accept the Risk and Continue"

**Safari:**
1. Click "Show Details"
2. Click "visit this website"
3. Click "Visit Website" in the dialog

## Features That Require HTTPS

✅ **Pronunciation Practice (Shadowing)**
- Recording your voice
- Comparing with original audio
- Getting pronunciation feedback

✅ **All other features work fine with HTTP:**
- Text generation
- Vocabulary lookup
- Grammar explanations
- Practice drills
- Chat with AI tutor
- Export to Anki

## Troubleshooting

### "Certificate files not found"
Run `python generate_cert.py` first to create the certificates.

### "cryptography not installed"
Run `pip install cryptography` or `pip install -r requirements.txt`

### Browser still won't allow microphone
1. Make sure you're using `https://` (not `http://`)
2. Clear browser cache and cookies
3. Check browser permissions for microphone access
4. Try a different browser (Chrome/Edge have best support)

### Port 8000 already in use
If you're already running the HTTP version, stop it first (Ctrl+C).

## For Production Deployment

⚠️ **Do NOT use self-signed certificates in production!**

For production deployment:
- Use a proper certificate from Let's Encrypt (free)
- Or use a cloud platform's built-in SSL (Google Cloud Run, Heroku, etc.)
- These provide trusted certificates automatically

## Technical Details

The certificates are valid for:
- **Domain:** localhost, 127.0.0.1
- **Validity:** 365 days (regenerate after expiry)
- **Key Size:** 2048-bit RSA
- **Algorithm:** SHA-256

## Alternative: Use HTTP for Development

If you don't need the pronunciation features, you can skip HTTPS entirely:

```bash
# Just run with HTTP
python -m app.main
```

Then open: **http://localhost:8000**

All features except microphone access will work perfectly!

---

**Questions?** Check the main [README.md](README.md) or [QUICK_START.md](QUICK_START.md) for more information.
