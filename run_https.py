"""
Run LinguaAgents with HTTPS for local development.
This enables microphone access which requires a secure context.
"""

import os
import sys

# Check if certificates exist
if not os.path.exists("cert.key") or not os.path.exists("cert.pem"):
    print("=" * 60)
    print("ERROR: SSL certificates not found!")
    print("=" * 60)
    print("\nPlease generate certificates first by running:")
    print("  python generate_cert.py")
    print("\nThen run this script again.")
    print("=" * 60)
    sys.exit(1)

# Import uvicorn
try:
    import uvicorn
except ImportError:
    print("Error: uvicorn not installed")
    print("Install it with: pip install uvicorn")
    sys.exit(1)

if __name__ == "__main__":
    print("=" * 60)
    print("Starting LinguaAgents with HTTPS...")
    print("=" * 60)
    print("\nServer will be available at:")
    print("  https://localhost:8000")
    print("\nNote: Your browser will show a security warning because")
    print("this is a self-signed certificate. Click 'Advanced' and")
    print("'Proceed to localhost' to continue.")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="./cert.key",
        ssl_certfile="./cert.pem",
        reload=True
    )
