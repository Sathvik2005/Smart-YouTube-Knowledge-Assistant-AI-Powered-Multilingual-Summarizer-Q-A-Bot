"""
Translation service for multilingual support.
Uses OpenClaw LLM for translation via prompt engineering.
"""

import logging
from typing import Optional
from app.core.openclaw_client import get_openclaw_client

logger = logging.getLogger(__name__)


class TranslationService:
    """Service for translating text between supported languages."""
    
    SUPPORTED_LANGUAGES = {
        'english': 'English',
        'hindi': 'Hindi (हिंदी)',
        'telugu': 'Telugu (తెలుగు)',
        'kannada': 'Kannada (ಕನ್ನಡ)',
        'tamil': 'Tamil (தமிழ்)'
    }
    
    def __init__(self):
        """Initialize the translation service."""
        self.llm_client = get_openclaw_client()
    
    async def translate(
        self,
        text: str,
        target_language: str,
        source_language: str = "english",
        preserve_formatting: bool = True
    ) -> str:
        """
        Translate text to target language.
        
        Args:
            text: The text to translate
            target_language: Target language name
            source_language: Source language name
            preserve_formatting: Whether to preserve emojis and formatting
            
        Returns:
            str: Translated text
        """
        # No translation needed if same language
        if source_language.lower() == target_language.lower():
            return text
        
        # Skip translation if target is English (most content is already English)
        if target_language.lower() == 'english':
            return text
        
        logger.info(f"Translating from {source_language} to {target_language}")
        
        # Build translation prompt
        prompt = self._build_translation_prompt(
            text, 
            target_language, 
            source_language,
            preserve_formatting
        )
        
        try:
            # Generate translation using LLM
            translated_text = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=2000,
                temperature=0.3  # Low temperature for accurate translation
            )
            
            logger.info("Translation completed successfully")
            return translated_text.strip()
        
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            # Return original text if translation fails
            logger.warning("Returning original text due to translation failure")
            return text
    
    def _build_translation_prompt(
        self,
        text: str,
        target_language: str,
        source_language: str,
        preserve_formatting: bool
    ) -> str:
        """Build the prompt for translation."""
        
        target_lang_full = self.SUPPORTED_LANGUAGES.get(
            target_language.lower(), 
            target_language.capitalize()
        )
        
        source_lang_full = self.SUPPORTED_LANGUAGES.get(
            source_language.lower(), 
            source_language.capitalize()
        )
        
        formatting_instruction = ""
        if preserve_formatting:
            formatting_instruction = "\n- Preserve all emojis, bullet points, and formatting"
        
        prompt = f"""You are a professional translator. Translate the following text from {source_lang_full} to {target_lang_full}.

TRANSLATION RULES:
- Translate accurately while maintaining the original meaning
- Keep the same tone and style
- Do NOT translate proper nouns, technical terms, or brand names{formatting_instruction}
- Provide ONLY the translated text, no explanations

TEXT TO TRANSLATE:
{text}

TRANSLATED TEXT:"""
        
        return prompt
    
    async def translate_summary(
        self,
        summary_text: str,
        target_language: str
    ) -> str:
        """
        Translate a video summary while preserving structure.
        
        Args:
            summary_text: The summary text
            target_language: Target language
            
        Returns:
            str: Translated summary
        """
        return await self.translate(
            text=summary_text,
            target_language=target_language,
            preserve_formatting=True
        )
    
    async def translate_answer(
        self,
        answer_text: str,
        target_language: str
    ) -> str:
        """
        Translate a Q&A answer.
        
        Args:
            answer_text: The answer text
            target_language: Target language
            
        Returns:
            str: Translated answer
        """
        return await self.translate(
            text=answer_text,
            target_language=target_language,
            preserve_formatting=True
        )
    
    @staticmethod
    def is_supported_language(language: str) -> bool:
        """
        Check if the language is supported.
        
        Args:
            language: Language name or code
            
        Returns:
            bool: True if supported
        """
        return language.lower() in TranslationService.SUPPORTED_LANGUAGES
    
    @staticmethod
    def get_language_display_name(language: str) -> str:
        """
        Get display name for a language.
        
        Args:
            language: Language name
            
        Returns:
            str: Display name with native script
        """
        return TranslationService.SUPPORTED_LANGUAGES.get(
            language.lower(),
            language.capitalize()
        )


# Global service instance
_service: Optional[TranslationService] = None


def get_translation_service() -> TranslationService:
    """
    Get or create the global translation service instance.
    
    Returns:
        TranslationService: The translation service
    """
    global _service
    if _service is None:
        _service = TranslationService()
    return _service
