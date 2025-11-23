# LinguaAgents - Video Demo Script

## Video Length: 5-7 minutes

---

## Opening (0:00 - 0:30)

### Visual: Application homepage with three-column layout

**Narrator:**

"Hi! I'm going to show you LinguaAgents - an AI-powered language learning system that goes far beyond traditional chatbots. Unlike asking an AI for random exercises, LinguaAgents uses multiple specialized agents that actively track your knowledge gaps, generate targeted content, and proactively guide your learning journey."

### Visual: Highlight the three columns - Reader, AI Tutor, Dashboard

"As you can see, the interface is divided into three sections: a reading area on the left, an AI tutor in the center, and a personalized dashboard on the right. Let's see how this all works together."

---

## The Problem (0:30 - 1:00)

### Visual: Show language dropdown selector, select Spanish

**Narrator:**

"If you're learning a language at the B1 to B2 level, you know the struggle. You need more than vocabulary flashcards. You need context. You need to encounter grammar in realistic situations. And most importantly, you need a system that remembers what YOU specifically struggle with."

### Visual: Quick screenshot of a generic chatbot conversation

"A regular chatbot might answer your questions, but it won't remember your weak points. It won't generate new content specifically targeting YOUR gaps. That's where LinguaAgents is different."

---

## Feature 1: Intelligent Text Generation (1:00 - 2:00)

### Visual: Click "Generate Text" button

**Narrator:**

"Let's start by generating some reading material. I'll click Generate Text and choose a topic - let's say 'cooking'."

### Visual: Fill in the modal - Topic: "cooking", Level: B2, Length: Medium

"I'm learning at B2 level, so I'll select that. Behind the scenes, LinguaAgents has a **Content Manager agent** that does something clever..."

### Visual: Text appears in the reader

"It checks my personal database for grammar concepts I've marked as 'Practice Needed' and intentionally includes those structures in the generated text. This isn't random content - it's personalized to MY learning gaps."

### Visual: Show system message in chat: "I've generated text focusing on: Subjunctive Mood, Present Perfect"

"See this message? The system is telling me it specifically targeted the grammar I need to practice. That's agentic behavior - it's not just responding, it's planning and acting on my behalf."

---

## Feature 2: Context-Based Vocabulary Learning (2:00 - 3:00)

### Visual: Highlight a word in the text (e.g., "esmerarme")

**Narrator:**

"Now let's say I'm reading this text about cooking, and I encounter a word I don't know - 'esmerarme'. I just highlight it..."

### Visual: Selection menu pops up with "Translate", "Explain Grammar", "Practice Speaking"

"A menu appears. I'll click 'Translate'. Now the **Linguistic Analyst agent** kicks in."

### Visual: Analysis modal opens with formatted explanation

"Look at this - I get not just a translation, but a full explanation with examples. This is rendered in clean markdown format, making it easy to read. And notice the 'Add to Vocabulary' button."

### Visual: Click "Add to Vocabulary"

"When I add this word, something important happens. The system stores it in my personal database with:"
- The exact context where I saw it
- A priority score for spaced repetition
- A lookup count to track how often I've needed this word

### Visual: Show dashboard updating - word count increases, word appears in vocabulary list

"See the dashboard update? That word is now tracked. The system will remember it for future practice."

---

## Feature 3: Grammar Discovery and Practice (3:00 - 4:00)

### Visual: Highlight a grammar structure in the text (e.g., "Espero que salga perfecto")

**Narrator:**

"But vocabulary is just one piece. Let's say I encounter this phrase with the subjunctive mood. I'll highlight it and click 'Explain Grammar'."

### Visual: Grammar explanation appears

"The Linguistic Analyst explains WHY the subjunctive is used here - because of the verb 'Espero'. This is learning in context, not abstract rules."

### Visual: Click "Mark for Practice"

"Now I can mark this for practice. Watch what happens in the chat..."

### Visual: Confirmation message, then prompt to practice now

"The system immediately offers to practice this concept. This is **proactive teaching**. Let's accept."

---

## Feature 4: Intelligent Practice Drills (4:00 - 5:00)

### Visual: Chat shows a contextual drill

**Narrator:**

"Now the **Drill Sergeant agent** takes over. Look at this exercise - it's not generic. It's based on the text I just read about cooking AND targets the subjunctive mood I need to practice."

### Visual: Type an answer in the chat input

"Let me try to answer... I'll type a sentence using the subjunctive."

### Visual: Submit answer, receive feedback

"And I get instant feedback from the AI. If I make a mistake, it explains what went wrong and provides the correct form."

### Visual: Click "Get Practice Drill" to show another type

"I can also request practice drills at any time. The system pulls from my vocabulary list and creates exercises using words I'm actually trying to learn."

---

## Feature 5: Pronunciation Practice (5:00 - 5:45)

### Visual: Highlight a sentence, click "Practice Speaking"

**Narrator:**

"Now for something really cool - pronunciation practice. I'll highlight this sentence and click 'Practice Speaking'."

### Visual: Shadowing modal opens

"This opens the shadowing interface. First, I'll listen to the sentence..."

### Visual: Click "Listen" button

"Now I'll record myself saying it..."

### Visual: Click "Record", speak, then stop

"The **Shadowing Evaluator agent** compares my pronunciation with the original. It uses Levenshtein distance and AI analysis to give me specific feedback."

### Visual: Results show similarity score and detailed feedback

"I get a similarity score and detailed feedback on what sounds I need to improve. This requires HTTPS for microphone access, which the project includes setup scripts for."

---

## Feature 6: Data Ownership & Export (5:45 - 6:15)

### Visual: Show dashboard with statistics

**Narrator:**

"Throughout this session, the system has been tracking everything. My dashboard shows:"
- Words learned today
- Total vocabulary
- Grammar concepts practiced
- Review queue with spaced repetition

### Visual: Click "Export to Anki"

"And here's something crucial - I own my data. I can export everything to Anki format with one click. This CSV file contains all my vocabulary with context sentences."

### Visual: Show downloaded CSV file briefly

"No vendor lock-in. My learning progress is mine to keep."

---

## Technical Architecture (6:15 - 6:45)

### Visual: Show a simple diagram or just the code structure

**Narrator:**

"Let's talk about what makes this 'agentic'. Under the hood, LinguaAgents uses:"

"**Four Specialized AI Agents:**
1. Content Manager - Generates targeted reading materials
2. Linguistic Analyst - Provides translations and explanations
3. Drill Sergeant - Creates personalized exercises
4. Shadowing Evaluator - Evaluates pronunciation

"**Persistent Memory:** An SQLite database tracks your vocabulary, grammar gaps, and learning history

"**Adaptive Behavior:** Each agent accesses this shared knowledge to make decisions. The Content Manager checks what grammar you need. The Drill Sergeant pulls from your vocabulary list. They're not just responding - they're planning and acting autonomously."

---

## Why It's Different from a Chatbot (6:45 - 7:15)

### Visual: Side-by-side comparison graphic or just text overlay

**Narrator:**

"So why is this better than asking ChatGPT for language help?

**Stateless Chatbot:**
- Forgets what you learned yesterday
- Generates random exercises
- No spaced repetition
- No data export

**LinguaAgents:**
- Remembers every word and grammar concept
- Generates content targeting YOUR gaps
- Built-in spaced repetition with priority scoring
- Full data ownership with export

This isn't augmented conversation - it's an autonomous learning system that manages your progress."

---

## Closing (7:15 - 7:30)

### Visual: Show the GitHub repo or project page

**Narrator:**

"LinguaAgents is open source and ready to deploy. It runs on FastAPI with Google's Gemini AI, uses browser-native speech APIs to keep costs down, and stores everything in a portable SQLite database."

"The complete implementation includes:"
- Full-stack application with modern UI
- Four working AI agents
- Comprehensive documentation
- Docker deployment support
- HTTPS setup for microphone access

### Visual: Final shot of the application in use

"This is what AI agents should do - not just chat, but actively guide, remember, and adapt. Thanks for watching!"

---

## B-Roll Suggestions (Visual Overlays Throughout)

1. **Code snippets** showing agent definitions (briefly)
2. **Database schema** diagram (simple visualization)
3. **Workflow diagram** showing agent interactions
4. **Multiple language support** - quickly switch between Spanish, French, German
5. **Mobile/tablet view** - responsive design showcase
6. **Stats growing** - time-lapse of vocabulary count increasing

---

## Key Talking Points to Hit (For Judges/Evaluation)

### ✅ Agent Architecture
- "Four specialized agents each with distinct roles"
- "Shared persistent state via SQLite database"
- "Agents query the database to make decisions"
- "Proactive behavior - system initiates practice without being asked"

### ✅ Usefulness Beyond Chatbot
- "Remembers everything across sessions"
- "Generates targeted content based on YOUR gaps"
- "Spaced repetition with priority scoring"
- "Data ownership with export"
- "Context-first learning - not isolated Q&A"

### ✅ Implementation Quality
- "Full-stack FastAPI backend"
- "Clean separation: Database → Models → Agents → API → Frontend"
- "Type-safe with Pydantic models"
- "Comprehensive error handling"
- "Production-ready with Docker support"
- "Works offline after initial setup"

### ✅ Innovation
- "Priority scoring algorithm for vocabulary review"
- "Markdown rendering for better readability"
- "Browser-native speech APIs (zero cost)"
- "Self-signed SSL certificates for local HTTPS"
- "Adaptive text generation targeting weak grammar"

---

## Demo Tips

### Do:
- Show actual usage, not just clicking buttons
- Let the AI responses play out (don't skip)
- Explain WHY each feature matters for learning
- Show the dashboard updating in real-time
- Demonstrate errors/corrections (shows it's working)

### Don't:
- Rush through features
- Skip the "why this is agentic" explanations
- Forget to show the database/memory aspect
- Ignore the evaluation criteria points
- Make it too technical (balance for general audience)

---

## Script Variations

### Short Version (3 minutes)
Focus on: Text Generation → Vocabulary → One Drill → Export

### Long Version (10 minutes)
Add: Multiple languages, grammar marking workflow, full shadowing demo, technical deep-dive

### Technical Version (for judges)
Emphasize: Agent architecture, state management, decision-making logic, code structure

---

## Success Metrics to Mention

- "Supports 8 languages out of the box"
- "~2,600 lines of production-ready code"
- "Four fully implemented AI agents"
- "Complete learning workflow from input to export"
- "Zero vendor lock-in - all data exportable"
- "Works with any modern browser"
- "Can run completely locally with Docker"

---

## Final Hook

**Narrator:**
"The future of AI in education isn't smarter chatbots - it's agents that remember, plan, and adapt to each learner. LinguaAgents shows what's possible when we move beyond conversation to true agentic behavior. The code is open source, the system is ready, and it's actually useful for real language learners right now."

---

## End Screen Text Overlay

```
LinguaAgents
Adaptive Language Learning with AI Agents

GitHub: [your-repo-url]
Documentation: README.md
Try it: docker pull [image-name]

Built with: FastAPI • Google Gemini • LangGraph
License: MIT
```

---

# Recording Checklist

- [ ] Test all features before recording
- [ ] Clear browser cache for clean demo
- [ ] Have vocabulary already added (for drill demo)
- [ ] Prepare 2-3 grammar concepts marked "Practice Needed"
- [ ] Test microphone/shadowing feature with HTTPS
- [ ] Have a generated text ready (backup)
- [ ] Set recording resolution to 1920x1080
- [ ] Use clear, enthusiastic voice
- [ ] Add subtle background music (optional)
- [ ] Include timestamps in description
- [ ] Add captions/subtitles for accessibility
