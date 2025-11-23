"""
Database layer for LinguaAgents.
Manages SQLite connection and CRUD operations for vocabulary and grammar tracking.
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
from contextlib import contextmanager


class Database:
    def __init__(self, db_path: str = "user_data.db"):
        self.db_path = db_path
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self):
        """Initialize database schema."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Vocabulary table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vocabulary (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word TEXT NOT NULL,
                    context_sentence TEXT,
                    translation TEXT,
                    status TEXT DEFAULT 'New',
                    lookup_count INTEGER DEFAULT 1,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    priority_score REAL DEFAULT 0.0,
                    language TEXT DEFAULT 'es'
                )
            """)

            # Grammar concepts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS grammar_concepts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    concept TEXT NOT NULL UNIQUE,
                    status TEXT DEFAULT 'New',
                    practice_count INTEGER DEFAULT 0,
                    last_practiced TIMESTAMP,
                    language TEXT DEFAULT 'es'
                )
            """)

            # User sessions/texts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reading_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text_content TEXT NOT NULL,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    language TEXT DEFAULT 'es'
                )
            """)

    # Vocabulary CRUD operations

    def add_vocabulary(self, word: str, context_sentence: str, translation: str,
                      language: str = 'es') -> int:
        """Add or update vocabulary word."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Check if word already exists
            cursor.execute("""
                SELECT id, lookup_count FROM vocabulary
                WHERE word = ? AND language = ?
            """, (word, language))
            existing = cursor.fetchone()

            if existing:
                # Update existing word
                cursor.execute("""
                    UPDATE vocabulary
                    SET lookup_count = lookup_count + 1,
                        last_seen = CURRENT_TIMESTAMP,
                        context_sentence = ?,
                        translation = ?,
                        priority_score = (lookup_count + 1) *
                            (JULIANDAY('now') - JULIANDAY(last_seen))
                    WHERE id = ?
                """, (context_sentence, translation, existing['id']))
                return existing['id']
            else:
                # Insert new word
                cursor.execute("""
                    INSERT INTO vocabulary
                    (word, context_sentence, translation, language, priority_score)
                    VALUES (?, ?, ?, ?, 1.0)
                """, (word, context_sentence, translation, language))
                word_id = cursor.lastrowid
                return word_id

    def update_priority_score(self, vocab_id: int):
        """Calculate and update priority score for vocabulary review."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE vocabulary
                SET priority_score = lookup_count *
                    (JULIANDAY('now') - JULIANDAY(last_seen))
                WHERE id = ?
            """, (vocab_id,))

    def get_vocabulary(self, language: Optional[str] = None,
                      status: Optional[str] = None,
                      limit: int = 100) -> List[Dict[str, Any]]:
        """Get vocabulary words with optional filters."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM vocabulary WHERE 1=1"
            params = []

            if language:
                query += " AND language = ?"
                params.append(language)

            if status:
                query += " AND status = ?"
                params.append(status)

            query += " ORDER BY priority_score DESC, last_seen DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_vocabulary_for_review(self, language: str = 'es', limit: int = 10) -> List[Dict[str, Any]]:
        """Get high-priority vocabulary for review."""
        return self.get_vocabulary(language=language, status='Learning', limit=limit)

    def update_vocabulary_status(self, vocab_id: int, status: str):
        """Update vocabulary status (New/Learning/Known)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE vocabulary SET status = ? WHERE id = ?
            """, (status, vocab_id))

    # Grammar concepts CRUD operations

    def add_grammar_concept(self, concept: str, language: str = 'es') -> int:
        """Add a grammar concept."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    INSERT INTO grammar_concepts (concept, language)
                    VALUES (?, ?)
                """, (concept, language))
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                # Concept already exists
                cursor.execute("""
                    SELECT id FROM grammar_concepts
                    WHERE concept = ? AND language = ?
                """, (concept, language))
                return cursor.fetchone()['id']

    def get_grammar_concepts(self, language: Optional[str] = None,
                            status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get grammar concepts with optional filters."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM grammar_concepts WHERE 1=1"
            params = []

            if language:
                query += " AND language = ?"
                params.append(language)

            if status:
                query += " AND status = ?"
                params.append(status)

            query += " ORDER BY practice_count ASC"

            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def update_grammar_status(self, concept_id: int, status: str):
        """Update grammar concept status."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE grammar_concepts
                SET status = ?, last_practiced = CURRENT_TIMESTAMP,
                    practice_count = practice_count + 1
                WHERE id = ?
            """, (status, concept_id))

    def get_weak_grammar(self, language: str = 'es', limit: int = 3) -> List[str]:
        """Get grammar concepts that need practice."""
        concepts = self.get_grammar_concepts(
            language=language,
            status='Practice Needed'
        )
        if not concepts:
            # If no "Practice Needed", get least practiced New concepts
            all_concepts = self.get_grammar_concepts(language=language)
            concepts = sorted(all_concepts, key=lambda x: x['practice_count'])[:limit]

        return [c['concept'] for c in concepts[:limit]]

    # Reading sessions

    def save_reading_session(self, text_content: str, title: str = None,
                            language: str = 'es') -> int:
        """Save a reading session."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO reading_sessions (text_content, title, language)
                VALUES (?, ?, ?)
            """, (text_content, title, language))
            return cursor.lastrowid

    def get_recent_sessions(self, language: Optional[str] = None,
                           limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent reading sessions."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM reading_sessions"
            params = []

            if language:
                query += " WHERE language = ?"
                params.append(language)

            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    # Export functionality

    def export_vocabulary_csv(self, language: Optional[str] = None) -> str:
        """Export vocabulary to CSV format for Anki."""
        vocab = self.get_vocabulary(language=language, limit=10000)

        lines = ["Word,Translation,Context,Status\n"]
        for v in vocab:
            word = v['word'].replace('"', '""')
            translation = v['translation'].replace('"', '""') if v['translation'] else ''
            context = v['context_sentence'].replace('"', '""') if v['context_sentence'] else ''
            status = v['status']
            lines.append(f'"{word}","{translation}","{context}","{status}"\n')

        return ''.join(lines)

    # Stats

    def get_stats(self, language: str = 'es') -> Dict[str, Any]:
        """Get learning statistics."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Words learned today
            cursor.execute("""
                SELECT COUNT(*) as count FROM vocabulary
                WHERE language = ? AND DATE(last_seen) = DATE('now')
            """, (language,))
            words_today = cursor.fetchone()['count']

            # Total vocabulary
            cursor.execute("""
                SELECT COUNT(*) as count FROM vocabulary
                WHERE language = ?
            """, (language,))
            total_words = cursor.fetchone()['count']

            # Known words
            cursor.execute("""
                SELECT COUNT(*) as count FROM vocabulary
                WHERE language = ? AND status = 'Known'
            """, (language,))
            known_words = cursor.fetchone()['count']

            # Grammar concepts practiced
            cursor.execute("""
                SELECT COUNT(*) as count FROM grammar_concepts
                WHERE language = ?
            """, (language,))
            grammar_count = cursor.fetchone()['count']

            return {
                'words_today': words_today,
                'total_words': total_words,
                'known_words': known_words,
                'grammar_concepts': grammar_count
            }


# Global database instance
db = Database()
