"""
LinguaAgents - Adaptive Language Learning System
FastAPI backend with AI-powered agents for context-based learning.
"""

import os
from typing import List
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv
import logging
from app.models import (
    TextGenerationRequest, TextGenerationResponse,
    TextImportRequest, SelectionAnalysisRequest, AnalysisResponse,
    VocabularyAddRequest, VocabularyStatusUpdate, VocabularyItem,
    GrammarConceptRequest, GrammarConceptItem,
    DrillGenerationRequest, DrillResponse,
    DrillResponseSubmission, DrillEvaluationResponse,
    ShadowingEvaluationRequest, ShadowingEvaluationResponse,
    ChatMessageRequest, ChatResponse,
    StatsResponse, ExportResponse, LanguagesResponse, LanguageInfo
)
from app.database import db
from app.agents import (
    content_manager, linguistic_analyst,
    drill_sergeant, shadowing_evaluator,
    LANGUAGE_INFO
)

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="LinguaAgents",
    description="Adaptive Language Learning System with AI Agents",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(message)s',
    handlers=[logging.StreamHandler()]
)
log = logging.getLogger("app")
log.setLevel(logging.INFO)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors and log them."""
    log.error("="*60)
    log.error("VALIDATION ERROR (422)")
    log.error("="*60)
    log.error(f"URL: {request.url}")
    log.error(f"Method: {request.method}")
    log.error("Validation errors:")
    for error in exc.errors():
        log.error(f"  - Field: {error['loc']}")
        log.error(f"    Type: {error['type']}")
        log.error(f"    Message: {error['msg']}")

    # Try to log the request body
    try:
        body = await request.body()
        log.error(f"Request body: {body.decode()}")
    except:
        pass

    log.error("="*60)

    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )


# Main page
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main application page."""
    return templates.TemplateResponse("index.html", {"request": request})


# Language information
@app.get("/api/languages", response_model=LanguagesResponse)
async def get_languages():
    """Get list of supported languages."""
    languages = [
        LanguageInfo(code=code, name=info['name'], native_name=info['native'])
        for code, info in LANGUAGE_INFO.items()
    ]
    return LanguagesResponse(languages=languages)


# Text generation and import
@app.post("/api/text/generate", response_model=TextGenerationResponse)
async def generate_text(request: TextGenerationRequest):
    """Generate a reading text with targeted grammar."""
    try:
        # Get weak grammar concepts from database
        weak_grammar = db.get_weak_grammar(language=request.language, limit=3)

        # Generate text
        result = content_manager.generate_text(
            topic=request.topic,
            language=request.language,
            level=request.level,
            weak_grammar=weak_grammar,
            length=request.length
        )

        # Save to database
        session_id = db.save_reading_session(
            text_content=result['text_content'],
            title=result['title'],
            language=request.language
        )

        return TextGenerationResponse(
            text_content=result['text_content'],
            title=result['title'],
            session_id=session_id,
            targeted_grammar=result['targeted_grammar']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/text/import", response_model=TextGenerationResponse)
async def import_text(request: TextImportRequest):
    """Import user's own text."""
    try:
        result = content_manager.parse_user_text(
            text_content=request.text_content,
            title=request.title,
            language=request.language
        )

        session_id = db.save_reading_session(
            text_content=result['text_content'],
            title=result['title'],
            language=request.language
        )

        return TextGenerationResponse(
            text_content=result['text_content'],
            title=result['title'],
            session_id=session_id,
            targeted_grammar=result['targeted_grammar']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Text analysis
@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_selection(request: SelectionAnalysisRequest):
    """Analyze selected text (word or grammar)."""
    try:
        result = linguistic_analyst.analyze_selection(
            selected_text=request.selected_text,
            context_sentence=request.context_sentence,
            analysis_type=request.analysis_type,
            language=request.language
        )
        return AnalysisResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Vocabulary management
@app.post("/api/vocabulary/add")
async def add_vocabulary(request: VocabularyAddRequest):
    """Add vocabulary word to learning deck."""
    try:
        vocab_id = db.add_vocabulary(
            word=request.word,
            context_sentence=request.context_sentence,
            translation=request.translation,
            language=request.language
        )
        return {"success": True, "vocab_id": vocab_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/vocabulary/status")
async def update_vocabulary_status(request: VocabularyStatusUpdate):
    """Update vocabulary word status."""
    try:
        db.update_vocabulary_status(request.vocab_id, request.status)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/vocabulary/list")
async def get_vocabulary(language: str = "es", limit: int = 100):
    """Get vocabulary list."""
    try:
        vocab = db.get_vocabulary(language=language, limit=limit)
        return {"vocabulary": vocab}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/vocabulary/review")
async def get_review_queue(language: str = "es", limit: int = 10):
    """Get vocabulary due for review."""
    try:
        vocab = db.get_vocabulary_for_review(language=language, limit=limit)
        return {"review_queue": vocab}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Grammar concepts
@app.post("/api/grammar/add")
async def add_grammar_concept(request: GrammarConceptRequest):
    """Mark a grammar concept for practice."""
    try:
        concept_id = db.add_grammar_concept(
            concept=request.concept,
            language=request.language
        )
        # Mark as "Practice Needed"
        db.update_grammar_status(concept_id, "Practice Needed")
        return {"success": True, "concept_id": concept_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/grammar/list")
async def get_grammar_concepts(language: str = "es"):
    """Get grammar concepts."""
    try:
        concepts = db.get_grammar_concepts(language=language)
        return {"concepts": concepts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Practice drills
@app.post("/api/drill/generate", response_model=DrillResponse)
async def generate_drill(request: DrillGenerationRequest):
    """Generate a practice drill."""
    log.info("="*60)
    log.info("DRILL GENERATION REQUEST")
    log.info("="*60)
    log.info(f"Drill Type: {request.drill_type}")
    log.info(f"Language: {request.language}")
    log.info(f"Target Concept: {request.target_concept}")
    log.info(f"Context Text Length: {len(request.context_text) if request.context_text else 0} chars")

    try:
        # Get context data if needed
        vocabulary_list = None
        if request.drill_type == 'vocabulary':
            log.info("Fetching vocabulary for review...")
            vocab_items = db.get_vocabulary_for_review(language=request.language, limit=5)
            vocabulary_list = [v['word'] for v in vocab_items]
            log.info(f"Found {len(vocabulary_list)} vocabulary words: {vocabulary_list}")

        log.info("Calling drill_sergeant.generate_drill()...")
        result = drill_sergeant.generate_drill(
            drill_type=request.drill_type,
            language=request.language,
            context_text=request.context_text,
            target_concept=request.target_concept,
            vocabulary_list=vocabulary_list
        )

        log.info("Drill generated successfully!")
        log.info(f"Question: {result['question'][:100]}...")
        log.info(f"Has Hint: {result['hint'] is not None}")
        log.info(f"Has Expected Answer: {result['expected_answer'] is not None}")
        log.info("="*60)

        return DrillResponse(**result)
    except Exception as e:
        log.error("="*60)
        log.error("DRILL GENERATION ERROR")
        log.error("="*60)
        log.error(f"Error Type: {type(e).__name__}")
        log.error(f"Error Message: {str(e)}")
        log.error("="*60)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/drill/evaluate", response_model=DrillEvaluationResponse)
async def evaluate_drill(request: DrillResponseSubmission):
    """Evaluate user's drill response."""
    try:
        result = drill_sergeant.evaluate_drill_response(
            user_answer=request.user_answer,
            correct_answer=request.correct_answer,
            language=request.language
        )
        return DrillEvaluationResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Pronunciation/Shadowing
@app.post("/api/shadowing/evaluate", response_model=ShadowingEvaluationResponse)
async def evaluate_pronunciation(request: ShadowingEvaluationRequest):
    """Evaluate pronunciation via shadowing."""
    try:
        result = shadowing_evaluator.evaluate_pronunciation(
            original_text=request.original_text,
            user_transcript=request.user_transcript,
            language=request.language
        )
        return ShadowingEvaluationResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Chat/General interaction
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatMessageRequest):
    """General chat with AI tutor."""
    try:
        # Simple chat using linguistic analyst for now
        result = linguistic_analyst.analyze_selection(
            selected_text=request.message,
            context_sentence=request.context_text or request.message,
            analysis_type='phrase',
            language=request.language
        )

        return ChatResponse(
            response=result['explanation'],
            suggestions=[]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Statistics
@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(language: str = "es"):
    """Get learning statistics."""
    try:
        stats = db.get_stats(language=language)
        review_queue = db.get_vocabulary_for_review(language=language, limit=5)

        vocab_items = [
            VocabularyItem(
                id=v['id'],
                word=v['word'],
                translation=v['translation'],
                context_sentence=v['context_sentence'],
                status=v['status'],
                lookup_count=v['lookup_count'],
                priority_score=v['priority_score']
            )
            for v in review_queue
        ]

        return StatsResponse(
            words_today=stats['words_today'],
            total_words=stats['total_words'],
            known_words=stats['known_words'],
            grammar_concepts=stats['grammar_concepts'],
            review_queue=vocab_items
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Export
@app.get("/api/export/vocabulary")
async def export_vocabulary(language: str = None):
    """Export vocabulary to CSV for Anki."""
    try:
        csv_content = db.export_vocabulary_csv(language=language)
        filename = f"lingua_agents_vocabulary_{language or 'all'}.csv"

        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Startup/Shutdown events
@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    log.info("="*60)
    log.info("LINGUAAGENTS STARTING")
    log.info("="*60)
    log.info("Adaptive Language Learning System")
    log.info("Version: 1.0.0")
    log.info("Logging configured and active")
    log.info("="*60)


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
