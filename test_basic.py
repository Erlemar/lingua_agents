"""
Basic test script to verify LinguaAgents functionality
"""

from app.database import db

print("Testing LinguaAgents Database Operations...")
print("=" * 50)

# Test 1: Add vocabulary
print("\n1. Testing vocabulary operations...")
vocab_id = db.add_vocabulary(
    word="hola",
    context_sentence="Hola, ¿cómo estás?",
    translation="hello",
    language="es"
)
print(f"✓ Added vocabulary word with ID: {vocab_id}")

# Test 2: Retrieve vocabulary
vocab_list = db.get_vocabulary(language="es", limit=10)
print(f"✓ Retrieved {len(vocab_list)} vocabulary items")
if vocab_list:
    print(f"  Example: {vocab_list[0]['word']} = {vocab_list[0]['translation']}")

# Test 3: Add grammar concept
print("\n2. Testing grammar concepts...")
grammar_id = db.add_grammar_concept(
    concept="Present Subjunctive",
    language="es"
)
print(f"✓ Added grammar concept with ID: {grammar_id}")

# Test 4: Update grammar status
db.update_grammar_status(grammar_id, "Practice Needed")
print(f"✓ Updated grammar status to 'Practice Needed'")

# Test 5: Get weak grammar
weak_grammar = db.get_weak_grammar(language="es", limit=3)
print(f"✓ Found {len(weak_grammar)} grammar concepts needing practice")
if weak_grammar:
    print(f"  Example: {weak_grammar[0]}")

# Test 6: Save reading session
print("\n3. Testing reading sessions...")
session_id = db.save_reading_session(
    text_content="Esta es una prueba de texto en español.",
    title="Test Article",
    language="es"
)
print(f"✓ Saved reading session with ID: {session_id}")

# Test 7: Get stats
print("\n4. Testing statistics...")
stats = db.get_stats(language="es")
print(f"✓ Statistics retrieved:")
print(f"  - Words today: {stats['words_today']}")
print(f"  - Total words: {stats['total_words']}")
print(f"  - Known words: {stats['known_words']}")
print(f"  - Grammar concepts: {stats['grammar_concepts']}")

# Test 8: Export CSV
print("\n5. Testing CSV export...")
csv_content = db.export_vocabulary_csv(language="es")
lines = csv_content.split('\n')
print(f"✓ Generated CSV with {len(lines)} lines")
print(f"  Header: {lines[0]}")

print("\n" + "=" * 50)
print("All database tests passed! ✓")
print("\nNext steps:")
print("1. Add your Google Gemini API key to the .env file")
print("2. Run the application: python -m app.main")
print("3. Open http://localhost:8000 in your browser")
