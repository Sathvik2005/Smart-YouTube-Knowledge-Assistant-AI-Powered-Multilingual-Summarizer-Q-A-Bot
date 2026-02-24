"""
Quiz generation service for creating questions from video content.
"""

import logging
from typing import List, Dict, Any
from app.core.openclaw_client import get_openclaw_client
from app.services.transcript_service import Transcript

logger = logging.getLogger(__name__)


class QuizService:
    """Service for generating quiz questions from video transcripts."""
    
    def __init__(self):
        """Initialize the quiz service."""
        self.llm_client = get_openclaw_client()
    
    async def generate_quiz(
        self,
        transcript: Transcript,
        num_questions: int = 5,
        difficulty: str = "medium"
    ) -> List[Dict[str, Any]]:
        """
        Generate quiz questions from video transcript.
        
        Args:
            transcript: Video transcript
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
            
        Returns:
            List of quiz questions with answers
        """
        try:
            logger.info(f"Generating {num_questions} quiz questions at {difficulty} difficulty")
            
            # Prepare the prompt
            prompt = f"""Based on the following video transcript, generate {num_questions} multiple-choice quiz questions at {difficulty} difficulty level.

Transcript:
{transcript.full_text[:3000]}

Generate exactly {num_questions} questions in this exact format:

Q1: [Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]
Correct: [A/B/C/D]
Explanation: [Brief explanation]

Q2: [Question text]
...

Make questions {difficulty} difficulty and cover key concepts from the video."""

            # Generate quiz
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=1500,
                temperature=0.7
            )
            
            # Parse the response into structured format
            questions = self._parse_quiz_response(response, num_questions)
            
            logger.info(f"Successfully generated {len(questions)} quiz questions")
            return questions
            
        except Exception as e:
            logger.error(f"Error generating quiz: {str(e)}")
            raise Exception(f"Failed to generate quiz: {str(e)}")
    
    def _parse_quiz_response(self, response: str, expected_count: int) -> List[Dict[str, Any]]:
        """Parse LLM response into structured quiz questions."""
        questions = []
        
        # Split by question markers
        lines = response.strip().split('\n')
        current_question = None
        current_options = []
        correct_answer = None
        explanation = ""
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('Q') and ':' in line:
                # Save previous question if exists
                if current_question and current_options:
                    questions.append({
                        'question': current_question,
                        'options': current_options,
                        'correct': correct_answer or 'A',
                        'explanation': explanation.strip()
                    })
                
                # Start new question
                current_question = line.split(':', 1)[1].strip()
                current_options = []
                correct_answer = None
                explanation = ""
            
            elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                option = line[2:].strip()
                current_options.append({
                    'letter': line[0],
                    'text': option
                })
            
            elif line.startswith('Correct:'):
                correct_answer = line.split(':', 1)[1].strip().upper()[0]
            
            elif line.startswith('Explanation:'):
                explanation = line.split(':', 1)[1].strip()
        
        # Add last question
        if current_question and current_options:
            questions.append({
                'question': current_question,
                'options': current_options,
                'correct': correct_answer or 'A',
                'explanation': explanation.strip()
            })
        
        return questions[:expected_count]
    
    def format_quiz_for_display(self, questions: List[Dict[str, Any]], show_answers: bool = False) -> str:
        """
        Format quiz questions for display.
        
        Args:
            questions: List of quiz questions
            show_answers: Whether to show correct answers
            
        Returns:
            Formatted quiz string
        """
        if not questions:
            return "No quiz questions available."
        
        output = ["📝 *Quiz Time!*\n"]
        
        for i, q in enumerate(questions, 1):
            output.append(f"*Question {i}:*")
            output.append(q['question'])
            output.append("")
            
            for opt in q['options']:
                output.append(f"{opt['letter']}) {opt['text']}")
            
            if show_answers:
                output.append(f"\n✅ *Correct Answer:* {q['correct']}")
                if q.get('explanation'):
                    output.append(f"💡 {q['explanation']}")
            
            output.append("\n" + "─" * 40 + "\n")
        
        return '\n'.join(output)


# Global service instance
_service = None


def get_quiz_service() -> QuizService:
    """Get or create the global quiz service instance."""
    global _service
    if _service is None:
        _service = QuizService()
    return _service
