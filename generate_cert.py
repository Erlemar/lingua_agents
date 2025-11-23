"""
Generate self-signed SSL certificates for local HTTPS development.
Run this once before starting the server with HTTPS.
"""

import os
from datetime import datetime, timedelta

try:
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
except ImportError:
    print("Error: cryptography library not found.")
    print("Install it with: pip install cryptography")
    exit(1)

def generate_self_signed_cert():
    """Generate a self-signed certificate for localhost."""

    # Generate private key
    print("Generating private key...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    # Create certificate
    print("Generating certificate...")
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"State"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, u"City"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"LinguaAgents"),
        x509.NameAttribute(NameOID.COMMON_NAME, u"localhost"),
    ])

    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        private_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=365)
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName(u"localhost"),
            x509.DNSName(u"127.0.0.1"),
        ]),
        critical=False,
    ).sign(private_key, hashes.SHA256(), default_backend())

    # Write private key to file
    print("Writing private key to cert.key...")
    with open("cert.key", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # Write certificate to file
    print("Writing certificate to cert.pem...")
    with open("cert.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    print("\n" + "=" * 60)
    print("✓ SSL certificates generated successfully!")
    print("=" * 60)
    print("\nFiles created:")
    print("  - cert.key (private key)")
    print("  - cert.pem (certificate)")
    print("\nTo use HTTPS, run the server with:")
    print("  python run_https.py")
    print("\nThen open: https://localhost:8000")
    print("\nNote: Your browser will show a security warning because")
    print("this is a self-signed certificate. Click 'Advanced' and")
    print("'Proceed to localhost' to continue.")
    print("=" * 60)

if __name__ == "__main__":
    if os.path.exists("cert.key") or os.path.exists("cert.pem"):
        response = input("Certificates already exist. Regenerate? (y/n): ")
        if response.lower() != 'y':
            print("Aborted.")
            exit(0)

    generate_self_signed_cert()
