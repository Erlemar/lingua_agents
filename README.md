# LinguaAgents - Adaptive Language Learning System

An AI-powered language learning platform that uses context-based learning, adaptive tutoring, and intelligent agents to help learners progress from B1 to B2 level.

## Features

### Core Functionality
- **Context-First Learning**: All learning happens within authentic texts and stories
- **AI-Powered Text Generation**: Creates reading materials targeting your weak grammar points
- **Smart Vocabulary Tracking**: Click-to-lookup with spaced repetition system (SRS)
- **Grammar-Focused Drills**: Contextual practice exercises based on your gaps
- **Pronunciation Practice**: Shadowing exercises with speech evaluation
- **Multi-Language Support**: Spanish, French, German, Italian, Portuguese, Russian, Japanese, Chinese

### AI Agents
1. **ContentManager**: Generates contextual reading materials with targeted grammar
2. **LinguisticAnalyst**: Provides instant translations and grammar explanations
3. **DrillSergeant**: Creates personalized practice exercises
4. **ShadowingEvaluator**: Evaluates pronunciation accuracy

### User Interface
- **Three-Column Layout**:
  - Left (50%): Interactive text reader with selection capabilities
  - Center (30%): AI tutor chat interface
  - Right (20%): Dashboard with stats and review queue
- **Export Functionality**: Download vocabulary as CSV for Anki

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Google Gemini AI**: Gemini 1.5 Flash (speed) and Pro (complex tasks)
- **LangGraph**: Agent state management
- **SQLite**: Local database for user data

### Frontend
- **HTML/CSS/JavaScript**: Vanilla JS for maximum compatibility
- **Web Speech API**: Browser-native TTS and STT (zero-cost)
- **Responsive Design**: Works on desktop and tablet

## Installation

### Prerequisites
- Python 3.9 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Setup Steps

1. **Clone or download the repository**
   ```bash
   cd ai_capston_project_language_partner
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

5. **Run the application**

   **Option A: HTTP (Standard)**
   ```bash
   python -m app.main
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn app.main:app --reload
   ```

   Then navigate to: `http://localhost:8000`

   **Option B: HTTPS (Required for Microphone Access)**

   If you want to use the pronunciation/shadowing features, you need HTTPS:

   ```bash
   # First, install cryptography if not already installed
   pip install cryptography

   # Generate SSL certificates (one-time setup)
   python generate_cert.py

   # Run with HTTPS
   python run_https.py
   ```

   Then navigate to: `https://localhost:8000`

   **Note:** Your browser will show a security warning because this is a self-signed certificate. Click "Advanced" and "Proceed to localhost" to continue. This is safe for local development.

6. **Open your browser**
   - For basic features: `http://localhost:8000`
   - For microphone access: `https://localhost:8000` (see HTTPS setup above)

## Usage Guide

### Getting Started

1. **Select Your Target Language**: Choose from the language dropdown in the header
2. **Generate or Import Text**:
   - Click "Generate Text" to create AI-generated reading material
   - Or click "Import Text" to paste your own content

### Learning Workflow

#### 1. Reading & Vocabulary Building
- Read the text in the left column
- Highlight any word or phrase you don't know
- Click "Translate" for vocabulary or "Explain Grammar" for structures
- Add words to your vocabulary deck for later review

#### 2. Grammar Practice
- When you encounter a grammar concept you don't understand
- Highlight the relevant text and click "Explain Grammar"
- Mark it for practice to receive targeted exercises
- The system will automatically include this grammar in future generated texts

#### 3. Practice Drills
- Click "Get Practice Drill" in the chat interface
- The AI will generate contextual exercises based on:
  - Grammar concepts you've marked for practice
  - Vocabulary you're learning
  - The current text you're reading
- Type your answer and get instant feedback

#### 4. Pronunciation Practice
- Highlight a sentence you want to practice
- Click "Practice Speaking"
- Listen to the pronunciation
- Record yourself speaking
- Get similarity score and feedback

#### 5. Review & Export
- Check your dashboard for:
  - Daily word count
  - Review queue (words needing practice)
  - Overall progress stats
- Export your vocabulary to Anki CSV format for external SRS practice

### Tips for Effective Learning

- **Start with generated texts**: They target your weak points automatically
- **Add context**: Always add words with their context sentence for better retention
- **Practice immediately**: When you mark grammar for practice, do a drill right away
- **Regular review**: Check your review queue daily
- **Use shadowing**: Pronunciation practice helps cement vocabulary and grammar

## Project Structure

```
lingua-agents/
├── app/
│   ├── main.py              # FastAPI application & endpoints
│   ├── agents.py            # AI agents (ContentManager, etc.)
│   ├── database.py          # SQLite operations
│   ├── models.py            # Pydantic data models
│   ├── templates/
│   │   └── index.html       # Main UI
│   └── static/
│       ├── style.css        # Styling
│       └── app.js           # Client-side logic
├── user_data.db             # SQLite database (created on first run)
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (create from .env.example)
└── README.md
```

## API Endpoints

### Text Management
- `POST /api/text/generate` - Generate AI reading text
- `POST /api/text/import` - Import user's own text

### Analysis
- `POST /api/analyze` - Analyze selected text (word/grammar)

### Vocabulary
- `POST /api/vocabulary/add` - Add word to vocabulary
- `POST /api/vocabulary/status` - Update word status
- `GET /api/vocabulary/list` - Get vocabulary list
- `GET /api/vocabulary/review` - Get review queue

### Grammar
- `POST /api/grammar/add` - Mark grammar for practice
- `GET /api/grammar/list` - Get grammar concepts

### Practice
- `POST /api/drill/generate` - Generate practice drill
- `POST /api/drill/evaluate` - Evaluate drill response

### Pronunciation
- `POST /api/shadowing/evaluate` - Evaluate pronunciation

### Other
- `GET /api/stats` - Get learning statistics
- `GET /api/export/vocabulary` - Export to CSV
- `GET /api/languages` - Get supported languages

## Database Schema

### vocabulary
- `id`: Primary key
- `word`: The lemma/word
- `context_sentence`: Where the user saw it
- `translation`: English translation
- `status`: "New", "Learning", or "Known"
- `lookup_count`: Number of times clicked
- `last_seen`: Timestamp
- `priority_score`: Calculated for SRS
- `language`: Language code

### grammar_concepts
- `id`: Primary key
- `concept`: Grammar concept name
- `status`: "New", "Practice Needed", or "Mastered"
- `practice_count`: Number of practice sessions
- `last_practiced`: Timestamp
- `language`: Language code

### reading_sessions
- `id`: Primary key
- `text_content`: The reading text
- `title`: Text title
- `created_at`: Timestamp
- `language`: Language code

## Deployment

### Docker (Recommended)

A Dockerfile is provided for containerized deployment:

```bash
docker build -t lingua-agents .
docker run -p 8000:8000 -e GOOGLE_API_KEY=your_key lingua-agents
```

### Google Cloud Run

1. Build and push container:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT/lingua-agents
   ```

2. Deploy:
   ```bash
   gcloud run deploy lingua-agents \
     --image gcr.io/YOUR_PROJECT/lingua-agents \
     --platform managed \
     --set-env-vars GOOGLE_API_KEY=your_key
   ```

## Browser Compatibility

### Speech Recognition (Recording)
- ✅ Chrome/Edge (desktop & Android)
- ✅ Safari (iOS 14.5+)
- ❌ Firefox (not supported)

### Speech Synthesis (Text-to-Speech)
- ✅ All modern browsers

**Note**: If speech recognition isn't available, the pronunciation feature will alert the user.

## Troubleshooting

### "Error generating text"
- Check your Google Gemini API key is correct in `.env`
- Ensure you have API quota remaining
- Check internet connection

### Speech recognition not working
- Use Chrome or Edge browser
- Grant microphone permissions when prompted
- Check that your microphone is working

### Database errors
- Delete `user_data.db` and restart (will lose all data)
- Check file permissions in the directory

### Port already in use
- Change the port in `.env` or run with: `uvicorn app.main:app --port 8001`

## Contributing

This is a capstone project for the AI Agents Intensive course. Feel free to fork and adapt for your own learning needs!

## License

MIT License - Feel free to use for educational purposes

## Acknowledgments

- Built with Google Gemini AI
- Powered by FastAPI and LangGraph
- Inspired by the need for effective B1-B2 language learning tools
