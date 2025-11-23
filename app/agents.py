"""
LangGraph agents for LinguaAgents.
Implements four specialized agents: ContentManager, LinguisticAnalyst, DrillSergeant, and ShadowingEvaluator.
"""

import os
import re
from typing import List, Dict, Any, Optional
import google.generativeai as genai
import Levenshtein
from dotenv import load_dotenv
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(message)s',
    handlers=[logging.StreamHandler()]
)
log = logging.getLogger("app")
log.setLevel(logging.INFO)
# Load environment variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

# Model configurations
FLASH_MODEL = genai.GenerativeModel('gemini-2.5-flash')
PRO_MODEL = genai.GenerativeModel('gemini-2.5-pro')


# Language metadata
LANGUAGE_INFO = {
    'es': {'name': 'Spanish', 'native': 'Español'},
    'fr': {'name': 'French', 'native': 'Français'},
    'de': {'name': 'German', 'native': 'Deutsch'},
    'it': {'name': 'Italian', 'native': 'Italiano'},
    'pt': {'name': 'Portuguese', 'native': 'Português'},
    'ru': {'name': 'Russian', 'native': 'Русский'},
    'ja': {'name': 'Japanese', 'native': '日本語'},
    'zh': {'name': 'Chinese', 'native': '中文'},
}


class ContentManager:
    """
    Agent responsible for generating contextual reading materials.
    Uses Gemini Pro for complex text generation with targeted grammar.
    """

    def __init__(self):
        self.model = PRO_MODEL

    def generate_text(self, topic: str, language: str, level: str,
                     weak_grammar: List[str], length: str = 'medium') -> Dict[str, Any]:
        """Generate a reading text targeting specific grammar concepts."""

        language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the target language')

        length_guide = {
            'short': '150-200 words',
            'medium': '300-400 words',
            'long': '500-600 words'
        }

        grammar_instruction = ""
        if weak_grammar:
            grammar_instruction = f"\n\nIMPORTANT: Include multiple examples of these grammar concepts: {', '.join(weak_grammar)}. Use them naturally within the context."

        prompt = f"""You are a language teacher creating reading material for {level} level {language_name} learners.

Topic: {topic}
Length: {length_guide.get(length, '300-400 words')}
Target Level: {level}{grammar_instruction}

Requirements:
1. Write an engaging, natural text appropriate for {level} level
2. Use authentic language that a native speaker would use
3. Include a mix of vocabulary - mostly familiar with some challenging words
4. Create a complete, coherent story or article
5. Format with paragraphs for readability

Write ONLY in {language_name}. Do not include translations or explanations."""

        try:
            response = self.model.generate_content(prompt)
            text_content = response.text.strip()

            # Generate a title
            title_prompt = f"""Based on this text, write ONE short title (3-6 words) in {language_name}.

Return ONLY the title itself, nothing else. No numbering, no options, no explanations. If you return several available options, select one at random and return only it.Can 

Text excerpt: {text_content[:200]}..."""

            title_response = FLASH_MODEL.generate_content(title_prompt)
            title_raw = title_response.text.strip().strip('"\'')
            print(f'{title_raw=}')

            # Parse to extract just the title if AI returned multiple options or numbered list
            title_lines = [line.strip() for line in title_raw.split('\n') if line.strip()]
            if title_lines:
                # Take the first non-empty line
                title = title_lines[0]
                # Remove common prefixes like "1.", "**", etc.
                title = re.sub(r'^[\d\.\)\*\-\s]+', '', title)
                title = title.strip('*"\'')
            else:
                title = "Reading Text"

            return {
                'text_content': text_content,
                'title': title,
                'targeted_grammar': weak_grammar
            }
        except Exception as e:
            return {
                'text_content': f"Error generating text: {str(e)}",
                'title': "Error",
                'targeted_grammar': []
            }

    def parse_user_text(self, text_content: str, title: Optional[str],
                       language: str) -> Dict[str, Any]:
        """Parse and validate user-provided text."""
        if not title:
            # Generate a title
            language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the language')
            title_prompt = f"""Based on this text, write ONE short title (3-6 words) in {language_name}.

Return ONLY the title itself, nothing else. No numbering, no options, no explanations.

Text excerpt: {text_content[:200]}..."""

            try:
                title_response = FLASH_MODEL.generate_content(title_prompt)
                title_raw = title_response.text.strip().strip('"\'')

                # Parse to extract just the title
                title_lines = [line.strip() for line in title_raw.split('\n') if line.strip()]
                if title_lines:
                    title = title_lines[0]
                    title = re.sub(r'^[\d\.\)\*\-\s]+', '', title)
                    title = title.strip('*"\'')
                else:
                    title = "Imported Text"
            except:
                title = "Imported Text"

        return {
            'text_content': text_content,
            'title': title,
            'targeted_grammar': []
        }


class LinguisticAnalyst:
    """
    Agent responsible for analyzing selected text.
    Provides translations, grammar explanations, and contextual learning.
    """

    def __init__(self):
        self.model = FLASH_MODEL

    def analyze_selection(self, selected_text: str, context_sentence: str,
                         analysis_type: str, language: str) -> Dict[str, Any]:
        """Analyze selected text and provide explanation."""

        language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the target language')

        if analysis_type == 'word':
            prompt = f"""You are a language teacher helping a student learn {language_name}.

The student selected this word/phrase: "{selected_text}"
In this context: "{context_sentence}"

Provide:
1. Translation to English
2. Brief explanation of meaning
3. Two example sentences using this word in different contexts (in {language_name})

Format your response clearly but concisely."""

        elif analysis_type == 'grammar':
            prompt = f"""You are a grammar expert teaching {language_name}.

The student selected this phrase: "{selected_text}"
In this context: "{context_sentence}"

Analyze the grammar:
1. **Grammar Concept:** [State the exact name, e.g., "Present Subjunctive" or "Past Perfect"]
2. **Why it's used here:** [Explain the reason]
3. **Rule:** [Explain in simple terms]
4. **Examples:** [Give two more examples in {language_name}]

Start with the exact grammar concept name on the first line. Be clear but concise."""

        else:  # phrase
            prompt = f"""You are a language teacher helping with {language_name}.

The student selected: "{selected_text}"
In this context: "{context_sentence}"

Explain:
1. The meaning of this phrase
2. When and how it's used
3. Any cultural or idiomatic aspects
4. Two example uses in different contexts (in {language_name})

Keep it practical and clear."""

        try:
            response = self.model.generate_content(prompt)
            explanation = response.text.strip()

            # Extract translation if it's a word
            translation = None
            grammar_concept = None

            if analysis_type == 'word':
                # Try to extract the first line as translation
                lines = explanation.split('\n')
                for line in lines:
                    if 'translation' in line.lower() or ':' in line:
                        translation = line.split(':', 1)[-1].strip()
                        break
                if not translation and lines:
                    translation = lines[0].strip()

            if analysis_type == 'grammar':
                # Try to extract grammar concept name
                lines = explanation.split('\n')

                # First try: look for "Grammar Concept:" line
                for line in lines:
                    if 'grammar concept' in line.lower() and ':' in line:
                        grammar_concept = line.split(':', 1)[-1].strip()
                        # Clean up markdown and formatting
                        grammar_concept = re.sub(r'\*\*|\*|__', '', grammar_concept)  # Remove markdown
                        grammar_concept = re.sub(r'\[|\]', '', grammar_concept)  # Remove brackets
                        grammar_concept = grammar_concept.strip('.,!? ')
                        break

                # Second try: look for common grammar keywords
                if not grammar_concept:
                    for line in lines:
                        if any(keyword in line.lower() for keyword in ['subjunctive', 'indicative', 'imperative',
                                                                       'conditional', 'perfect', 'imperfect',
                                                                       'preterite', 'future', 'present']):
                            # Extract just the grammar term
                            grammar_concept = line.split(':', 1)[-1].strip() if ':' in line else line.strip()
                            grammar_concept = re.sub(r'\*\*|\*|__', '', grammar_concept)
                            grammar_concept = re.sub(r'\[|\]', '', grammar_concept)
                            grammar_concept = grammar_concept.strip('.,!? ')
                            # Limit to first few words (concept name shouldn't be too long)
                            words = grammar_concept.split()
                            if len(words) > 4:
                                grammar_concept = ' '.join(words[:4])
                            break

                # Fallback: use the selected text (cleaned up)
                if not grammar_concept or grammar_concept == '' or len(grammar_concept) < 3:
                    grammar_concept = selected_text.strip()[:50]  # Limit length

            return {
                'explanation': explanation,
                'word_or_concept': selected_text,
                'translation': translation,
                'grammar_concept': grammar_concept,
                'examples': []  # Embedded in explanation
            }
        except Exception as e:
            return {
                'explanation': f"Error analyzing text: {str(e)}",
                'word_or_concept': selected_text,
                'translation': None,
                'grammar_concept': None,
                'examples': []
            }


class DrillSergeant:
    """
    Agent responsible for generating practice exercises.
    Creates contextual drills based on user's weak points.
    """

    def __init__(self):
        self.model = FLASH_MODEL

    def generate_drill(self, drill_type: str, language: str,
                      context_text: Optional[str] = None,
                      target_concept: Optional[str] = None,
                      vocabulary_list: Optional[List[str]] = None) -> Dict[str, Any]:
        """Generate a practice drill."""

        language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the target language')
        log.info(f'{drill_type=} {target_concept=} {context_text=}')
        if drill_type == 'contextual' and target_concept and context_text:
            prompt = f"""You are a language teacher creating a practice exercise for {language_name}.

Grammar concept to practice: {target_concept}
Context (student just read this): {context_text[:300]}...

Create ONE fill-in-the-blank or sentence construction exercise:
1. The exercise should use the grammar concept: {target_concept}
2. It should relate to the reading context
3. Provide a clear prompt
4. Keep it at B1-B2 level

Format:
QUESTION: [your question/prompt]
HINT: [optional hint]
ANSWER: [the ideal correct answer]

Be specific and clear."""

        elif drill_type == 'vocabulary' and vocabulary_list:
            prompt = f"""You are a language teacher creating a vocabulary exercise for {language_name}.

Words to practice: {', '.join(vocabulary_list[:5])}

Create a short paragraph (3-4 sentences) in {language_name} using these words naturally.
Then ask the student to translate it to English.

Format:
QUESTION: Translate this paragraph:
[your paragraph in {language_name}]
ANSWER: [a high-quality, natural English translation of the paragraph]"""

        elif drill_type == 'grammar' and target_concept:
            prompt = f"""Create a grammar exercise for {language_name} focusing on: {target_concept}

Create ONE sentence transformation or completion exercise.

Format:
QUESTION: [prompt]
HINT: [optional hint]
ANSWER: [the correct answer]

Level: B1-B2"""

        else:
            # General practice
            prompt = f"""Create a quick {language_name} language exercise at B1-B2 level.

Format:
QUESTION: [your question]
HINT: [optional hint]
ANSWER: [the expected correct answer]"""
            log.info(f'1{prompt=}')

        try:
            response = self.model.generate_content(prompt)
            log.info(f'{prompt=}')
            text = response.text.strip()
            log.info(f'{text=}')

            # Parse the response
            question = ""
            hint = None
            expected_answer = None

            lines = text.split('\n')
            current_section = None

            for line in lines:
                line = line.strip()
                if line.startswith('QUESTION:'):
                    current_section = 'question'
                    question = line.replace('QUESTION:', '').strip()
                elif line.startswith('HINT:'):
                    current_section = 'hint'
                    hint = line.replace('HINT:', '').strip()
                elif line.startswith('ANSWER:'):
                    current_section = 'answer'
                    expected_answer = line.replace('ANSWER:', '').strip()
                elif current_section == 'question' and line:
                    question += '\n' + line
                elif current_section == 'hint' and line:
                    hint = (hint or '') + '\n' + line
                elif current_section == 'answer' and line:
                    expected_answer = (expected_answer or '') + '\n' + line

            if not question:
                question = text

            # Fallback: if the LLM did not include an ANSWER section, request an ideal answer
            if not expected_answer or expected_answer.strip() == "":
                try:
                    answer_prompt = (
                        "Provide the ideal correct answer (one best answer) for the following exercise. "
                        "Respond with ONLY the answer, no explanations, no labels.\n\n"
                        f"Exercise:\n{question.strip()}"
                    )
                    answer_resp = self.model.generate_content(answer_prompt)
                    generated_answer = (answer_resp.text or "").strip()
                    if generated_answer:
                        expected_answer = generated_answer
                        log.info("Filled missing expected_answer via fallback generation.")
                    else:
                        log.warning("Fallback generation returned empty answer.")
                except Exception as e2:
                    log.warning(f"Failed to generate fallback expected answer: {e2}")

            return {
                'drill_type': drill_type,
                'question': question.strip(),
                'hint': hint.strip() if hint else None,
                'expected_answer': expected_answer.strip() if expected_answer else None
            }
        except Exception as e:
            return {
                'drill_type': drill_type,
                'question': f"Error generating drill: {str(e)}",
                'hint': None,
                'expected_answer': None
            }

    def evaluate_drill_response(self, user_answer: str, correct_answer: str,
                               language: str) -> Dict[str, Any]:
        """Evaluate user's answer to a drill."""

        language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the language')

        prompt = f"""You are a language teacher evaluating a student's answer in {language_name}.

Expected answer: {correct_answer}
Student's answer: {user_answer}

Evaluate:
1. Is the student's answer correct or acceptable? (Consider that there might be multiple valid answers)
2. Provide constructive feedback
3. If incorrect, explain what's wrong and provide the correction

Be encouraging but accurate. Format:
CORRECT: [Yes/No]
FEEDBACK: [your feedback]
CORRECTION: [if needed, the correct form]"""

        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()

            # Parse response
            is_correct = 'yes' in text.split('\n')[0].lower()
            feedback = text
            correction = None

            if 'CORRECTION:' in text:
                parts = text.split('CORRECTION:')
                feedback = parts[0].strip()
                correction = parts[1].strip()

            return {
                'is_correct': is_correct,
                'feedback': feedback,
                'correction': correction
            }
        except Exception as e:
            return {
                'is_correct': False,
                'feedback': f"Error evaluating response: {str(e)}",
                'correction': None
            }


class ShadowingEvaluator:
    """
    Agent responsible for evaluating pronunciation practice.
    Compares original text with transcribed speech.
    """

    def evaluate_pronunciation(self, original_text: str, user_transcript: str,
                              language: str) -> Dict[str, Any]:
        """Evaluate pronunciation by comparing texts."""

        # Calculate similarity using Levenshtein distance
        distance = Levenshtein.distance(
            original_text.lower(),
            user_transcript.lower()
        )
        max_len = max(len(original_text), len(user_transcript))

        if max_len == 0:
            similarity_score = 100.0
        else:
            similarity_score = ((max_len - distance) / max_len) * 100

        # If similarity is high, just give positive feedback
        if similarity_score >= 90:
            return {
                'similarity_score': round(similarity_score, 1),
                'feedback': f"Excellent! Your pronunciation is very accurate ({similarity_score:.1f}% match).",
                'differences': []
            }

        # For lower scores, use AI to analyze differences
        language_name = LANGUAGE_INFO.get(language, {}).get('name', 'the language')

        prompt = f"""You are a pronunciation coach for {language_name}.

Original text: "{original_text}"
What the student said (transcribed): "{user_transcript}"
Similarity score: {similarity_score:.1f}%

Analyze:
1. What pronunciation mistakes likely caused the differences?
2. Which sounds or words need practice?
3. Provide 2-3 specific tips for improvement

Be constructive and focus on the most important issues."""

        try:
            response = FLASH_MODEL.generate_content(prompt)
            feedback = response.text.strip()

            # Extract differences
            differences = []
            orig_words = original_text.lower().split()
            transcript_words = user_transcript.lower().split()

            for i, (o, t) in enumerate(zip(orig_words, transcript_words)):
                if o != t:
                    differences.append(f"'{o}' heard as '{t}'")

            return {
                'similarity_score': round(similarity_score, 1),
                'feedback': feedback,
                'differences': differences[:5]  # Limit to top 5
            }
        except Exception as e:
            return {
                'similarity_score': round(similarity_score, 1),
                'feedback': f"Score: {similarity_score:.1f}%. Keep practicing!",
                'differences': []
            }


# Global agent instances
content_manager = ContentManager()
linguistic_analyst = LinguisticAnalyst()
drill_sergeant = DrillSergeant()
shadowing_evaluator = ShadowingEvaluator()
