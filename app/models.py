"""
Pydantic models for LinguaAgents API.
Defines request/response schemas for all endpoints.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


# Request Models

class TextGenerationRequest(BaseModel):
    """Request for generating reading text."""
    topic: str = Field(..., description="Topic for text generation")
    language: str = Field(default='es', description="Target language code (es, fr, de, etc.)")
    level: str = Field(default='B2', description="CEFR level (A1, A2, B1, B2, C1, C2)")
    length: str = Field(default='medium', description="Text length (short, medium, long)")


class TextImportRequest(BaseModel):
    """Request for importing user's own text."""
    text_content: str = Field(..., description="The text content")
    title: Optional[str] = Field(None, description="Optional title")
    language: str = Field(default='es', description="Language code")


class SelectionAnalysisRequest(BaseModel):
    """Request for analyzing selected text."""
    selected_text: str = Field(..., description="The highlighted text")
    context_sentence: str = Field(..., description="Full sentence containing the selection")
    analysis_type: str = Field(..., description="Type: 'word', 'grammar', or 'phrase'")
    language: str = Field(default='es', description="Language code")


class VocabularyAddRequest(BaseModel):
    """Request to add vocabulary to learning deck."""
    word: str
    translation: str
    context_sentence: str
    language: str = 'es'


class VocabularyStatusUpdate(BaseModel):
    """Update vocabulary status."""
    vocab_id: int
    status: str = Field(..., description="Status: New, Learning, or Known")


class GrammarConceptRequest(BaseModel):
    """Request to mark grammar concept for practice."""
    concept: str = Field(..., description="Grammar concept name")
    language: str = Field(default='es', description="Language code")


class DrillGenerationRequest(BaseModel):
    """Request for generating practice drills."""
    drill_type: str = Field(..., description="Type: contextual, vocabulary, or grammar")
    context_text: Optional[str] = Field(default=None, description="Current reading text for context")
    language: str = Field(default='es', description="Language code")
    target_concept: Optional[str] = Field(default=None, description="Specific grammar concept to drill")


class DrillResponseSubmission(BaseModel):
    """User's response to a drill."""
    user_answer: str = Field(..., description="User's answer")
    correct_answer: str = Field(..., description="Expected correct answer")
    language: str = Field(default='es', description="Language code")


class ShadowingEvaluationRequest(BaseModel):
    """Request for evaluating pronunciation."""
    original_text: str = Field(..., description="Original sentence")
    user_transcript: str = Field(..., description="Transcribed text from user's speech")
    language: str = Field(default='es', description="Language code")


class ChatMessageRequest(BaseModel):
    """General chat message."""
    message: str = Field(..., description="User's message")
    context_text: Optional[str] = Field(None, description="Current reading text")
    language: str = Field(default='es', description="Language code")


# Response Models

class TextGenerationResponse(BaseModel):
    """Response containing generated text."""
    text_content: str
    title: str
    session_id: int
    targeted_grammar: List[str] = Field(default_factory=list, description="Grammar concepts included")


class AnalysisResponse(BaseModel):
    """Response from text analysis."""
    explanation: str = Field(..., description="Explanation or translation")
    word_or_concept: str = Field(..., description="The identified word or grammar concept")
    translation: Optional[str] = None
    grammar_concept: Optional[str] = None
    examples: List[str] = Field(default_factory=list, description="Example sentences")


class DrillResponse(BaseModel):
    """Response containing practice drill."""
    drill_type: str
    question: str
    hint: Optional[str] = None
    expected_answer: Optional[str] = None


class DrillEvaluationResponse(BaseModel):
    """Evaluation of user's drill response."""
    is_correct: bool
    feedback: str
    correction: Optional[str] = None


class ShadowingEvaluationResponse(BaseModel):
    """Evaluation of pronunciation."""
    similarity_score: float = Field(..., description="0-100 score")
    feedback: str
    differences: List[str] = Field(default_factory=list, description="Specific differences noted")


class VocabularyItem(BaseModel):
    """Vocabulary item."""
    id: int
    word: str
    translation: Optional[str]
    context_sentence: Optional[str]
    status: str
    lookup_count: int
    priority_score: float


class GrammarConceptItem(BaseModel):
    """Grammar concept item."""
    id: int
    concept: str
    status: str
    practice_count: int


class StatsResponse(BaseModel):
    """Learning statistics."""
    words_today: int
    total_words: int
    known_words: int
    grammar_concepts: int
    review_queue: List[VocabularyItem] = Field(default_factory=list)


class ChatResponse(BaseModel):
    """Chat response from AI tutor."""
    response: str
    suggestions: List[str] = Field(default_factory=list, description="Suggested next actions")


class ExportResponse(BaseModel):
    """CSV export data."""
    csv_content: str
    filename: str


class LanguageInfo(BaseModel):
    """Supported language information."""
    code: str
    name: str
    native_name: str


class LanguagesResponse(BaseModel):
    """List of supported languages."""
    languages: List[LanguageInfo]
