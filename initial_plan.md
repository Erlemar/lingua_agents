Here is a comprehensive Design Document for your **"LinguaAgents"** Capstone. It focuses on using the **Google Gen AI SDK (Gemini)** and a clean, modular architecture using **LangGraph** for state management.

---

# Project Name: LinguaAgents - Adaptive Immersion System

## 1. High-Level Overview
A personalized language learning interface bridging the B1-B2 gap. Unlike standard chatbots, this system anchors the conversation around specific **Texts (Context)**. It actively monitors user knowledge gaps, updates a local "knowledge graph" (vocabulary/grammar), and proactively generates practice drills based on that history.

### Core Philosophy
1.  **Context First:** All learning happens inside a story or article.
2.  **Agentic Tutor:** The system doesn't just reply; it tracks what you don't know and forces you to practice it.
3.  **Data Ownership:** User data is exportable (Anki/CSV).

---

## 2. Technology Stack

### Backend (Python)
*   **Framework:** **FastAPI** (Lightweight, fast, easy to serve as an API for the UI).
*   **LLM Engine:** **Google Generative AI SDK (`google-generativeai`)**. We will use **Gemini 1.5 Flash** (for speed/drills) and **Gemini 1.5 Pro** (for complex explanations/generation).
*   **Agent Framework:** **LangGraph** (built on LangChain). Essential for managing the "State" (Reading Mode vs. Practice Mode) and cyclic flows.
*   **Database:** **SQLite**. A single file (`user_data.db`). Zero configuration, easy to query, easy to backup.

### Frontend (Simple Web)
*   **Structure:** Plain **HTML/CSS/JavaScript** served by Jinja2 templates (included in FastAPI).
*   **Why not Streamlit?** You need specific text-selection events (`mouseup` to capture highlighted text). Streamlit struggles with this. A simple HTML page allows us to capture a selection and send it to the backend easily.
*   **Audio:** Browser native APIs (`window.speechSynthesis` for TTS and `MediaRecorder` for STT) to keep latency low and costs zero.

---

## 3. User Interface Layout

The screen is divided into three vertical columns:

1.  **The Reader (Left - 50%)**:
    *   Displays the current text.
    *   Allows text selection (highlighting).
    *   Context menu on highlight: "Translate Word", "Explain Grammar".
2.  **The Chat / Tutor (Center - 30%)**:
    *   Standard chat interface.
    *   Shows prompts from the agent ("Now try to write a sentence using...") and user inputs.
3.  **The Dashboard / Info (Right - 20%)**:
    *   **Stats:** "Words Learned Today: 5".
    *   **SRS Queue:** List of words due for review.
    *   **Export:** Button "Download Anki CSV".

---

## 4. Data Model (SQLite Schema)

We need two main tables to track the "Spaced Repetition" logic.

**Table: `vocabulary`**
*   `id`: Integer
*   `word`: String (The lemma, e.g., "correr")
*   `context_sentence`: String (Where user saw it)
*   `translation`: String
*   `status`: Enum ("New", "Learning", "Known")
*   `lookup_count`: Integer (How many times clicked)
*   `last_seen`: Timestamp
*   `priority_score`: Float (Calculated: `lookup_count * (days_since_last_seen)`)

**Table: `grammar_concepts`**
*   `id`: Integer
*   `concept`: String (e.g., "Subjunctive Mood", "Past Perfect")
*   `status`: Enum ("New", "Practice Needed", "Mastered")

---

## 5. Agent Architecture (LangGraph)

The logic is modeled as a state machine.

### The State Schema
```python
class AgentState(TypedDict):
    current_text: str
    current_mode: str # "reading", "drilling", "general_practice"
    user_query: str
    selected_text: str # The text the user highlighted
    chat_history: List[BaseMessage]
    feedback: str
```

### The Nodes (Agents)

#### Node 1: `ContentManager` (Uses Gemini 1.5 Pro)
*   **Role:** Generates text or parses user-pasted text.
*   **Prompt Logic:** "You are a language teacher. Generate a B2 level text about [TOPIC]. Include at least 3 instances of [WEAK_GRAMMAR_FROM_DB]."
*   **Output:** Returns the text to the UI.

#### Node 2: `LinguisticAnalyst` (Uses Gemini 1.5 Flash)
*   **Role:** Handles the specific queries on selected text.
*   **Trigger:** User highlights text -> "Explain".
*   **Logic:**
    1.  Identify if selection is a word or a phrase.
    2.  Provide definition/grammar breakdown.
    3.  **Crucial Step:** Ask the user via UI: "Is this new to you?"
    4.  If User says "Yes": Write to DB (`lookup_count += 1`).

#### Node 3: `DrillSergeant` (Uses Gemini 1.5 Flash)
*   **Role:** Creates exercises.
*   **Trigger:** User marks a concept as "New" OR User enters "General Practice" mode.
*   **Logic (Contextual):** "User just learned 'Subjunctive'. Generate 3 fill-in-the-blank sentences related to the text they just read, requiring the Subjunctive."
*   **Logic (General):** Query DB for top 10 words by `priority_score`. Generate a short paragraph using them and ask user to translate.

#### Node 4: `ShadowingEvaluator` (Python Logic + Gemini)
*   **Input:** Original Sentence (Text) + User Transcript (Text from STT).
*   **Logic:**
    1.  Compute Levenshtein Distance (Character difference).
    2.  If diff > threshold, send to Gemini: "Compare these two sentences. Explain the pronunciation mistake that likely caused the STT to transcribe it this way."

---

## 6. Detailed Functionality & Implementation Plan

### A. The "Content Source" Workflow
1.  User clicks **"Generate Text"**.
2.  Frontend asks: "Topic?" (e.g., "Space Travel").
3.  Backend queries SQLite for `grammar_concepts` where `status="Practice Needed"`.
4.  Backend calls `ContentManager` with prompt: *"Write a news article about Space Travel. Heavily use the 'Future Perfect' tense."*
5.  Text displays in the Reader column.

### B. The "Click-to-Explain" Workflow
1.  User highlights a word: *"lanzamiento"* (launch).
2.  Frontend detects selection `mouseup`. Shows floating button "Lookup".
3.  Clicking triggers API `/analyze_selection`.
4.  `LinguisticAnalyst` returns definition.
5.  UI displays definition + **"Add to Deck"** button.
6.  User clicks "Add". Backend updates `vocabulary` table (`status="New"`, `lookup_count=1`).

### C. The "Grammar Drill" Workflow
1.  User highlights a phrase: *"Espero que vengas"* (I hope you come).
2.  `LinguisticAnalyst` explains: "This is Subjunctive caused by 'Espero'".
3.  User clicks "I don't know this".
4.  **State Transition:** LangGraph moves to `DrillSergeant`.
5.  Chatbot proactively asks: *"Okay, let's lock this in. Based on the story, write a sentence saying 'The astronaut hopes the rocket lands safely'."*
6.  User types answer.
7.  Gemini evaluates and corrects.

### D. The "Shadowing" Workflow
1.  User clicks microphone icon next to a sentence.
2.  Frontend uses `SpeechSynthesis` to read the sentence (Native browser voice is fine for MVP).
3.  User clicks "Record" and speaks.
4.  Frontend uses `window.speechRecognition` (Web Speech API) or sends audio blob to backend (using Whisper API - optional but better). *Let's stick to Web Speech API for simplicity if language is supported, otherwise Whisper.*
5.  Frontend sends the recognized text to Backend.
6.  Backend compares strings. Returns score (e.g., "90% Match").

### E. The "Export" Workflow
1.  User clicks "Export to Anki".
2.  Backend performs SQL query: `SELECT word, translation, context_sentence FROM vocabulary`.
3.  Pandas DataFrame -> `to_csv`.
4.  Browser downloads file.

---

## 7. Project File Structure

```text
/lingua-agents
│
├── /app
│   ├── main.py              # FastAPI app
│   ├── agents.py            # LangGraph definitions & Gemini prompts
│   ├── database.py          # SQLite connection & CRUD operations
│   ├── models.py            # Pydantic models for API
│   └── /templates
│       └── index.html       # The single page UI
│
├── user_data.db             # SQLite file (created on run)
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## 8. Deployment Strategy

Since this is a Capstone, you want a live link to show off.

1.  **Containerization:** Create a `Dockerfile` that installs Python dependencies and exposes port 8080.
2.  **Google Cloud Run:**
    *   Perfect fit because we are using Google SDK.
    *   Command: `gcloud run deploy lingua-agents --source .`
    *   It scales to 0 (costs money only when used).
3.  **Environment Variables:**
    *   `GOOGLE_API_KEY`: Your Gemini API Key.

## 9. Evaluation Criteria (Self-Check)

*   [ ] **Did I use Agents?** Yes, `ContentManager` and `DrillSergeant` take autonomous actions based on user state.
*   [ ] **Is it useful?** Yes, it focuses on B1-B2 specific needs (grammar in context).
*   [ ] **Is the stack correct?** Python, LangGraph, Gemini SDK.

This plan is ambitious but achievable. The complexity lies in the **State Management** (LangGraph), not in the UI or the Parsing. Keep the UI "dumb" (just HTML/JS events) and the Backend "smart".