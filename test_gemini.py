"""
Quick test to verify Gemini API access and model availability.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv('GOOGLE_API_KEY')

if not api_key or api_key == 'your_api_key_here':
    print("❌ ERROR: GOOGLE_API_KEY not set in .env file")
    print("Please edit .env and add your API key from https://makersuite.google.com/app/apikey")
    exit(1)

print("Testing Gemini API access...")
print("=" * 50)

try:
    genai.configure(api_key=api_key)
    print("✓ API key configured")

    # Test Flash model
    print("\nTesting gemini-2.5-flash-latest...")
    flash_model = genai.GenerativeModel('gemini-2.5-flash')
    response = flash_model.generate_content("Say 'Hello' in Spanish")
    print(f"✓ Flash model works! Response: {response.text.strip()}")

    # Test Pro model
    print("\nTesting gemini-2.5-pro-latest...")
    pro_model = genai.GenerativeModel('gemini-2.5-pro')
    response = pro_model.generate_content("Say 'Hello' in French")
    print(f"✓ Pro model works! Response: {response.text.strip()}")

    print("\n" + "=" * 50)
    print("✅ All tests passed! Gemini API is working correctly.")
    print("\nYou can now run: python -m app.main")

except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nPossible issues:")
    print("1. Invalid API key - check your .env file")
    print("2. No API quota - check your Google Cloud console")
    print("3. Network connectivity - check your internet connection")
    print("\nGet your API key at: https://makersuite.google.com/app/apikey")
