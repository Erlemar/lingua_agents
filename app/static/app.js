// LinguaAgents - Client-side JavaScript

// Global state
let currentLanguage = 'es';
let currentText = '';
let selectedText = '';
let selectedContext = '';
let currentAnalysis = null;
let currentDrill = null;

// Speech Recognition and Synthesis
let recognition = null;
let synthesis = window.speechSynthesis;

// Markdown rendering helper
function renderMarkdown(text) {
    if (!text) {
        console.warn('renderMarkdown: empty text');
        return '';
    }

    try {
        if (typeof marked !== 'undefined') {
            // Configure marked for better security and formatting
            marked.setOptions({
                breaks: true,
                gfm: true
            });
            const result = marked.parse(text);
            return result;
        }
        // Fallback: simple markdown-like formatting
        return text
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.+?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
    } catch (error) {
        console.error('Error rendering markdown:', error);
        // Return plain text as fallback
        return text.replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    loadLanguages();
    loadStats();
});

// Initialize
function initializeApp() {
    // Initialize speech recognition if available
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
    }
}

// Event Listeners
function setupEventListeners() {
    // Header controls
    document.getElementById('languageSelect').addEventListener('change', (e) => {
        currentLanguage = e.target.value;
        loadStats();
    });
    document.getElementById('exportBtn').addEventListener('click', exportVocabulary);

    // Reader controls
    document.getElementById('generateTextBtn').addEventListener('click', () => showModal('generateModal'));
    document.getElementById('importTextBtn').addEventListener('click', () => showModal('importModal'));

    // Forms
    document.getElementById('generateForm').addEventListener('submit', handleGenerateText);
    document.getElementById('importForm').addEventListener('submit', handleImportText);

    // Chat
    document.getElementById('sendChatBtn').addEventListener('click', sendChatMessage);
    document.getElementById('getDrillBtn').addEventListener('click', () => getDrill());
    document.getElementById('chatInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });

    // Text selection
    document.getElementById('readerContent').addEventListener('mouseup', handleTextSelection);

    // Selection menu
    document.getElementById('translateBtn').addEventListener('click', () => analyzeSelection('word'));
    document.getElementById('explainGrammarBtn').addEventListener('click', () => analyzeSelection('grammar'));
    document.getElementById('shadowBtn').addEventListener('click', startShadowing);

    // Analysis modal buttons
    document.getElementById('addToVocabBtn').addEventListener('click', addToVocabulary);
    document.getElementById('addToGrammarBtn').addEventListener('click', addToGrammar);

    // Shadowing controls
    document.getElementById('playBtn').addEventListener('click', playOriginalAudio);
    document.getElementById('recordBtn').addEventListener('click', startRecording);
    document.getElementById('stopRecordBtn').addEventListener('click', stopRecording);
}

// Load languages
async function loadLanguages() {
    try {
        const response = await fetch('/api/languages');
        const data = await response.json();

        const select = document.getElementById('languageSelect');
        select.innerHTML = data.languages.map(lang =>
            `<option value="${lang.code}">${lang.name} (${lang.native_name})</option>`
        ).join('');

        select.value = currentLanguage;
    } catch (error) {
        console.error('Error loading languages:', error);
    }
}

// Load stats
async function loadStats() {
    try {
        const response = await fetch(`/api/stats?language=${currentLanguage}`);
        const data = await response.json();

        document.getElementById('wordsToday').textContent = data.words_today;
        document.getElementById('totalWords').textContent = data.total_words;
        document.getElementById('knownWords').textContent = data.known_words;
        document.getElementById('grammarCount').textContent = data.grammar_concepts;

        // Update review queue
        const reviewQueue = document.getElementById('reviewQueue');
        if (data.review_queue && data.review_queue.length > 0) {
            reviewQueue.innerHTML = data.review_queue.map(item => `
                <div class="vocab-item">
                    <div class="vocab-word">${item.word}</div>
                    <div class="vocab-translation">${item.translation || ''}</div>
                </div>
            `).join('');
        } else {
            reviewQueue.innerHTML = '<p class="empty-state-small">No words to review yet</p>';
        }

        // Load full vocabulary list
        loadVocabularyList();
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load vocabulary list
async function loadVocabularyList() {
    try {
        const response = await fetch(`/api/vocabulary/list?language=${currentLanguage}&limit=10`);
        const data = await response.json();

        const vocabList = document.getElementById('vocabList');
        if (data.vocabulary && data.vocabulary.length > 0) {
            vocabList.innerHTML = data.vocabulary.map(item => `
                <div class="vocab-item">
                    <div class="vocab-word">${item.word}</div>
                    <div class="vocab-translation">${item.translation || ''}</div>
                </div>
            `).join('');
        } else {
            vocabList.innerHTML = '<p class="empty-state-small">Start learning words!</p>';
        }
    } catch (error) {
        console.error('Error loading vocabulary:', error);
    }
}

// Generate text
async function handleGenerateText(e) {
    e.preventDefault();

    const topic = document.getElementById('topicInput').value;
    const level = document.getElementById('levelInput').value;
    const length = document.getElementById('lengthInput').value;

    closeModal('generateModal');
    showLoading();

    try {
        const response = await fetch('/api/text/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                topic,
                language: currentLanguage,
                level,
                length
            })
        });

        const data = await response.json();
        displayText(data.title, data.text_content);
        currentText = data.text_content;

        if (data.targeted_grammar && data.targeted_grammar.length > 0) {
            addMessage(`I've generated text focusing on: ${data.targeted_grammar.join(', ')}`, 'system');
        }
    } catch (error) {
        console.error('Error generating text:', error);
        alert('Error generating text. Please try again.');
    } finally {
        hideLoading();
    }
}

// Import text
async function handleImportText(e) {
    e.preventDefault();

    const title = document.getElementById('titleInput').value;
    const text_content = document.getElementById('textInput').value;

    closeModal('importModal');
    showLoading();

    try {
        const response = await fetch('/api/text/import', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text_content,
                title: title || null,
                language: currentLanguage
            })
        });

        const data = await response.json();
        displayText(data.title, data.text_content);
        currentText = data.text_content;
    } catch (error) {
        console.error('Error importing text:', error);
        alert('Error importing text. Please try again.');
    } finally {
        hideLoading();
    }
}

// Display text in reader
function displayText(title, content) {
    const readerContent = document.getElementById('readerContent');

    // Render content as markdown
    const renderedContent = renderMarkdown(content);

    readerContent.innerHTML = `
        <h3>${title}</h3>
        <div class="text-content">${renderedContent}</div>
    `;
}

// Handle text selection
function handleTextSelection(e) {
    const selection = window.getSelection();
    const text = selection.toString().trim();

    if (text.length > 0) {
        selectedText = text;

        // Get the full sentence (simple approximation)
        const fullText = e.currentTarget.textContent;
        const startIndex = Math.max(0, fullText.indexOf(text) - 100);
        const endIndex = Math.min(fullText.length, fullText.indexOf(text) + text.length + 100);
        selectedContext = fullText.substring(startIndex, endIndex);

        // Show selection menu
        const menu = document.getElementById('selectionMenu');
        const range = selection.getRangeAt(0);
        const rect = range.getBoundingClientRect();

        menu.style.top = `${rect.bottom + window.scrollY + 5}px`;
        menu.style.left = `${rect.left + window.scrollX}px`;
        menu.classList.remove('hidden');
    } else {
        document.getElementById('selectionMenu').classList.add('hidden');
    }
}

// Analyze selection
async function analyzeSelection(type) {
    document.getElementById('selectionMenu').classList.add('hidden');
    showLoading();

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                selected_text: selectedText,
                context_sentence: selectedContext,
                analysis_type: type,
                language: currentLanguage
            })
        });

        currentAnalysis = await response.json();
        showAnalysis(currentAnalysis, type);
    } catch (error) {
        console.error('Error analyzing selection:', error);
        alert('Error analyzing text. Please try again.');
    } finally {
        hideLoading();
    }
}

// Show analysis in modal
function showAnalysis(analysis, type) {
    document.getElementById('analysisTitle').textContent =
        type === 'word' ? 'Word Analysis' : 'Grammar Explanation';
    document.getElementById('analysisContent').innerHTML = renderMarkdown(analysis.explanation);

    // Show appropriate action buttons
    const addToVocabBtn = document.getElementById('addToVocabBtn');
    const addToGrammarBtn = document.getElementById('addToGrammarBtn');

    if (type === 'word') {
        addToVocabBtn.classList.remove('hidden');
        addToGrammarBtn.classList.add('hidden');
    } else if (type === 'grammar') {
        addToVocabBtn.classList.add('hidden');
        addToGrammarBtn.classList.remove('hidden');
    } else {
        addToVocabBtn.classList.add('hidden');
        addToGrammarBtn.classList.add('hidden');
    }

    showModal('analysisModal');
}

// Add to vocabulary
async function addToVocabulary() {
    if (!currentAnalysis) return;

    showLoading();
    try {
        await fetch('/api/vocabulary/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                word: currentAnalysis.word_or_concept,
                translation: currentAnalysis.translation || '',
                context_sentence: selectedContext,
                language: currentLanguage
            })
        });

        closeModal('analysisModal');
        loadStats();
        addMessage(`Added "${currentAnalysis.word_or_concept}" to your vocabulary!`, 'system');
    } catch (error) {
        console.error('Error adding vocabulary:', error);
        alert('Error adding to vocabulary. Please try again.');
    } finally {
        hideLoading();
    }
}

// Add to grammar practice
async function addToGrammar() {
    console.log('addToGrammar called');
    console.log('currentAnalysis:', currentAnalysis);

    if (!currentAnalysis) {
        console.error('No currentAnalysis available');
        alert('Error: No analysis data available');
        return;
    }

    if (!currentAnalysis.grammar_concept) {
        console.error('No grammar_concept in analysis:', currentAnalysis);
        alert('Error: Could not identify the grammar concept. Please try again.');
        return;
    }

    const grammarConcept = currentAnalysis.grammar_concept.trim();
    console.log(`Adding grammar concept: "${grammarConcept}"`);

    if (grammarConcept.length < 3 || grammarConcept === '**' || grammarConcept === '*') {
        console.error('Invalid grammar concept:', grammarConcept);
        alert('Error: Could not identify a valid grammar concept name.');
        return;
    }

    showLoading();
    try {
        await fetch('/api/grammar/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                concept: grammarConcept,
                language: currentLanguage
            })
        });

        closeModal('analysisModal');
        loadStats();
        addMessage(`Marked "${grammarConcept}" for practice!`, 'system');

        // Offer a drill
        setTimeout(() => {
            if (confirm('Would you like to practice this grammar concept now?')) {
                getDrill(grammarConcept);
            }
        }, 500);
    } catch (error) {
        console.error('Error adding grammar:', error);
        alert('Error marking for practice. Please try again.');
    } finally {
        hideLoading();
    }
}

// Get practice drill
async function getDrill(targetConcept = null) {
    showLoading();

    // Defensive: filter out event objects if accidentally passed
    if (targetConcept && typeof targetConcept === 'object' && 'isTrusted' in targetConcept) {
        targetConcept = null;
    }

    try {
        const response = await fetch('/api/drill/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                drill_type: targetConcept ? 'contextual' : 'vocabulary',
                context_text: currentText || null,
                language: currentLanguage,
                target_concept: targetConcept || null
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            console.error('Drill generation error:', errorData);
            throw new Error(errorData.detail || 'Failed to generate drill');
        }

        currentDrill = await response.json();
        console.log('Drill received:', currentDrill);
        console.log('Adding question to chat...');
        addMessage(currentDrill.question, 'ai');

        if (currentDrill.hint) {
            console.log('Adding hint to chat...');
            addMessage(`Hint: ${currentDrill.hint}`, 'system');
        }
    } catch (error) {
        console.error('Error getting drill:', error);
        addMessage('Error generating drill. Please try again.', 'system');
    } finally {
        hideLoading();
    }
}

// Send chat message
async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (!message) return;

    addMessage(message, 'user');
    input.value = '';

    // If there's a current drill, evaluate the response
    if (currentDrill && currentDrill.expected_answer) {
        evaluateDrill(message);
        return;
    }

    // Otherwise, general chat
    showLoading();
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message,
                context_text: currentText,
                language: currentLanguage
            })
        });

        const data = await response.json();
        addMessage(data.response, 'ai');
    } catch (error) {
        console.error('Error sending message:', error);
        addMessage('Error processing message. Please try again.', 'system');
    } finally {
        hideLoading();
    }
}

// Evaluate drill response
async function evaluateDrill(userAnswer) {
    showLoading();

    try {
        const response = await fetch('/api/drill/evaluate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_answer: userAnswer,
                correct_answer: currentDrill.expected_answer,
                language: currentLanguage
            })
        });

        const result = await response.json();
        addMessage(result.feedback, 'ai');

        if (result.correction) {
            addMessage(`Correct answer: ${result.correction}`, 'system');
        }

        currentDrill = null;
    } catch (error) {
        console.error('Error evaluating drill:', error);
        addMessage('Error evaluating response. Please try again.', 'system');
    } finally {
        hideLoading();
    }
}

// Add message to chat
function addMessage(text, type) {
    console.log(`addMessage called - type: ${type}, text length: ${text?.length}`);
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('chatMessages element not found!');
        return;
    }
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    const renderedContent = renderMarkdown(text);
    console.log(`Rendered markdown length: ${renderedContent?.length}`);
    messageDiv.innerHTML = renderedContent;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    console.log('Message added successfully');
}

// Shadowing/Pronunciation
function startShadowing() {
    document.getElementById('selectionMenu').classList.add('hidden');
    document.getElementById('shadowingText').textContent = selectedText;
    document.getElementById('shadowingResult').classList.add('hidden');
    showModal('shadowingModal');
}

function playOriginalAudio() {
    if (!synthesis) {
        alert('Text-to-speech not supported in this browser.');
        return;
    }

    const utterance = new SpeechSynthesisUtterance(selectedText);
    utterance.lang = getLanguageCode(currentLanguage);
    synthesis.speak(utterance);
}

function startRecording() {
    if (!recognition) {
        alert('Speech recognition not supported in this browser.');
        return;
    }

    recognition.lang = getLanguageCode(currentLanguage);

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        evaluatePronunciation(transcript);
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        alert('Error recording. Please try again.');
    };

    document.getElementById('recordBtn').classList.add('hidden');
    document.getElementById('stopRecordBtn').classList.remove('hidden');

    recognition.start();
}

function stopRecording() {
    if (recognition) {
        recognition.stop();
    }
    document.getElementById('recordBtn').classList.remove('hidden');
    document.getElementById('stopRecordBtn').classList.add('hidden');
}

async function evaluatePronunciation(transcript) {
    showLoading();

    try {
        const response = await fetch('/api/shadowing/evaluate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                original_text: selectedText,
                user_transcript: transcript,
                language: currentLanguage
            })
        });

        const result = await response.json();

        document.getElementById('shadowingScore').textContent =
            `Score: ${result.similarity_score}%`;
        document.getElementById('shadowingFeedback').innerHTML = renderMarkdown(result.feedback);
        document.getElementById('shadowingResult').classList.remove('hidden');
    } catch (error) {
        console.error('Error evaluating pronunciation:', error);
        alert('Error evaluating pronunciation. Please try again.');
    } finally {
        hideLoading();
    }
}

// Get language code for speech APIs
function getLanguageCode(lang) {
    const codes = {
        'es': 'es-ES',
        'fr': 'fr-FR',
        'de': 'de-DE',
        'it': 'it-IT',
        'pt': 'pt-PT',
        'ru': 'ru-RU',
        'ja': 'ja-JP',
        'zh': 'zh-CN'
    };
    return codes[lang] || 'en-US';
}

// Export vocabulary
async function exportVocabulary() {
    try {
        window.location.href = `/api/export/vocabulary?language=${currentLanguage}`;
    } catch (error) {
        console.error('Error exporting vocabulary:', error);
        alert('Error exporting vocabulary. Please try again.');
    }
}

// Modal helpers
function showModal(modalId) {
    document.getElementById(modalId).classList.remove('hidden');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.add('hidden');
}

// Loading overlay
function showLoading() {
    document.getElementById('loadingOverlay').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.add('hidden');
}

// Close modals when clicking outside
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.classList.add('hidden');
    }
});
