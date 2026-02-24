"""
Q&A service for answering questions about video transcripts.
Prevents hallucinations by grounding answers strictly in transcript context.
"""

import logging
from typing import Optional, List, Tuple
from dataclasses import dataclass
from app.core.openclaw_client import get_openclaw_client
from app.services.transcript_service import Transcript
from app.utils.text_chunker import TextChunker

logger = logging.getLogger(__name__)


@dataclass
class Answer:
    """Represents an answer to a question."""
    question: str
    answer: str
    is_found: bool
    source_context: Optional[str]
    language: str


class QAService:
    """Service for answering questions about video transcripts."""
    
    def __init__(self):
        """Initialize the Q&A service."""
        self.llm_client = get_openclaw_client()
        self.chunker = TextChunker(chunk_size=2000, overlap=200)
        
        # Fallback message when answer not found
        self.not_found_messages = {
            'english': "⚠️ This topic is not covered in the video transcript.",
            'hindi': "⚠️ यह विषय वीडियो ट्रांसक्रिप्ट में शामिल नहीं है।",
            'telugu': "⚠️ ఈ అంశం వీడియో ట్రాన్స్క్రిప్ట్‌లో కవర్ చేయబడలేదు.",
            'kannada': "⚠️ ಈ ವಿಷಯವನ್ನು ವೀಡಿಯೊ ಪ್ರತಿಲೇಖನದಲ್ಲಿ ಒಳಗೊಂಡಿಲ್ಲ.",
            'tamil': "⚠️ இந்த தலைப்பு வீடியோ டிரான்ஸ்கிரிப்டில் உள்ளடக்கப்படவில்லை."
        }
    
    async def answer_question(
        self,
        question: str,
        transcript: Transcript,
        language: str = "english",
        use_chunks: bool = True
    ) -> Answer:
        """
        Answer a question based on the video transcript.
        
        Args:
            question: The user's question
            transcript: The video transcript
            language: Target language for the answer
            use_chunks: Whether to use chunking for long transcripts
            
        Returns:
            Answer: The answer object
        """
        logger.info(f"Answering question: '{question}' in {language}")
        
        # Prepare transcript context
        if use_chunks and len(transcript.full_text) > 3000:
            # For long transcripts, find most relevant chunks
            relevant_context = self._find_relevant_context(
                question, 
                transcript.full_text
            )
        else:
            relevant_context = transcript.full_text[:5000]  # Use first 5000 chars
        
        # Build the Q&A prompt
        prompt = self._build_qa_prompt(question, relevant_context, language)
        
        try:
            # Generate answer using LLM
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=800,
                temperature=0.5  # Lower temperature for factual answers
            )
            
            # Check if the answer indicates topic not found
            is_found = self._is_answer_found(response)
            
            if not is_found:
                answer_text = self.not_found_messages.get(
                    language.lower(), 
                    self.not_found_messages['english']
                )
            else:
                answer_text = response.strip()
            
            answer = Answer(
                question=question,
                answer=answer_text,
                is_found=is_found,
                source_context=relevant_context if is_found else None,
                language=language
            )
            
            logger.info(f"Answer generated: found={is_found}")
            return answer
        
        except Exception as e:
            logger.error(f"Error answering question: {str(e)}")
            raise Exception(f"Failed to answer question: {str(e)}")
    
    def _find_relevant_context(
        self,
        question: str,
        full_text: str,
        max_context_length: int = 3000
    ) -> str:
        """
        Find the most relevant context from the transcript for the question.
        Uses simple keyword matching.
        
        Args:
            question: The question
            full_text: The full transcript text
            max_context_length: Maximum length of context to return
            
        Returns:
            str: Relevant context
        """
        # Chunk the text
        chunks = self.chunker.chunk_text(full_text)
        
        # Extract keywords from question
        question_lower = question.lower()
        question_words = set(
            word.strip('.,!?;:') 
            for word in question_lower.split() 
            if len(word) > 3
        )
        
        # Score each chunk
        chunk_scores = []
        for chunk in chunks:
            chunk_lower = chunk.lower()
            score = sum(1 for word in question_words if word in chunk_lower)
            chunk_scores.append((score, chunk))
        
        # Sort by score
        chunk_scores.sort(reverse=True, key=lambda x: x[0])
        
        # Get top chunks
        relevant_chunks = []
        total_length = 0
        
        for score, chunk in chunk_scores:
            if score == 0:
                break
            if total_length + len(chunk) > max_context_length:
                break
            relevant_chunks.append(chunk)
            total_length += len(chunk)
        
        # If no relevant chunks found, use beginning of transcript
        if not relevant_chunks:
            return full_text[:max_context_length]
        
        return ' '.join(relevant_chunks)
    
    def _build_qa_prompt(
        self,
        question: str,
        context: str,
        language: str
    ) -> str:
        """Build the prompt for question answering."""
        
        language_instruction = ""
        if language.lower() != "english":
            language_instruction = f"\nAnswer in {language.upper()} language."
        
        prompt = f"""You are a helpful AI assistant answering questions about a video transcript. Your task is to provide accurate, grounded answers based ONLY on the provided transcript context.

CRITICAL RULES:
1. Answer ONLY using information from the transcript below
2. If the answer is not in the transcript, respond with: "NOT_FOUND"
3. Do not make up or infer information
4. Be concise and clear
5. Cite specific parts of the transcript when possible{language_instruction}

TRANSCRIPT CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""
        
        return prompt
    
    def _is_answer_found(self, response: str) -> bool:
        """
        Check if the LLM found an answer or if the topic wasn't covered.
        
        Args:
            response: The LLM response
            
        Returns:
            bool: True if answer was found, False otherwise
        """
        response_lower = response.lower().strip()
        
        not_found_indicators = [
            'not_found',
            'not found',
            'not covered',
            'not mentioned',
            'no information',
            'not discussed',
            'not available',
            'cannot find',
            'does not mention',
            'not present'
        ]
        
        for indicator in not_found_indicators:
            if indicator in response_lower[:100]:  # Check first 100 chars
                return False
        
        return True
    
    def format_answer_for_display(self, answer: Answer) -> str:
        """
        Format the answer for Telegram display.
        
        Args:
            answer: The answer to format
            
        Returns:
            str: Formatted answer text
        """
        if not answer.is_found:
            return answer.answer
        
        output = []
        output.append(f"❓ *Question:* {answer.question}\n")
        output.append(f"💡 *Answer:*\n{answer.answer}")
        
        return '\n'.join(output)
    
    async def generate_suggested_questions(
        self,
        transcript: Transcript,
        num_questions: int = 3,
        language: str = "english"
    ) -> List[str]:
        """
        Generate suggested questions based on the transcript.
        
        Args:
            transcript: The transcript
            num_questions: Number of questions to generate
            language: Target language
            
        Returns:
            List[str]: List of suggested questions
        """
        # Use beginning of transcript for context
        context = transcript.full_text[:2000]
        
        prompt = f"""Based on the following video transcript, generate {num_questions} interesting questions that viewers might ask about the content.

TRANSCRIPT:
{context}

Generate {num_questions} questions (one per line):"""
        
        try:
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=300,
                temperature=0.7
            )
            
            # Parse questions
            questions = []
            for line in response.strip().split('\n'):
                line = line.strip()
                # Remove numbering
                line = line.lstrip('1234567890.- ').strip()
                if line and '?' in line:
                    questions.append(line)
                    if len(questions) >= num_questions:
                        break
            
            return questions
        
        except Exception as e:
            logger.error(f"Error generating questions: {str(e)}")
            return []


# Global service instance
_service: Optional[QAService] = None


def get_qa_service() -> QAService:
    """
    Get or create the global Q&A service instance.
    
    Returns:
        QAService: The Q&A service
    """
    global _service
    if _service is None:
        _service = QAService()
    return _service
