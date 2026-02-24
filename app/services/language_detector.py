"""
Language detection service for identifying user's preferred language.
"""

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


class LanguageDetector:
    """Detects the user's preferred language from their input."""
    
    # Language keywords and patterns
    LANGUAGE_PATTERNS = {
        'english': [
            r'\bin\s+english\b',
            r'\benglish\b',
            r'\bin\s+en\b',
        ],
        'hindi': [
            r'\bin\s+hindi\b',
            r'\bhindi\b',
            r'\bhindi\s+mein\b',
            r'\bin\s+hi\b',
        ],
        'telugu': [
            r'\bin\s+telugu\b',
            r'\btelugu\b',
            r'\btelugu\s+lo\b',
            r'\bin\s+te\b',
        ],
        'kannada': [
            r'\bin\s+kannada\b',
            r'\bkannada\b',
            r'\bkannada\s+alli\b',
            r'\bin\s+kn\b',
        ],
        'tamil': [
            r'\bin\s+tamil\b',
            r'\btamil\b',
            r'\btamil\s+il\b',
            r'\bin\s+ta\b',
        ]
    }
    
    # Default language
    DEFAULT_LANGUAGE = 'english'
    
    @staticmethod
    def detect_language(text: str) -> str:
        """
        Detect language from user input.
        
        Args:
            text: The user's text input
            
        Returns:
            str: Detected language name (lowercase)
        """
        if not text:
            return LanguageDetector.DEFAULT_LANGUAGE
        
        text_lower = text.lower()
        
        # Check for explicit language mentions
        for language, patterns in LanguageDetector.LANGUAGE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    logger.info(f"Detected language: {language}")
                    return language
        
        logger.info(f"No language detected, using default: {LanguageDetector.DEFAULT_LANGUAGE}")
        return LanguageDetector.DEFAULT_LANGUAGE
    
    @staticmethod
    def extract_query_without_language(text: str) -> str:
        """
        Remove language specifications from the query.
        
        Args:
            text: The user's text input
            
        Returns:
            str: Query with language mentions removed
        """
        if not text:
            return text
        
        # Remove common language phrases
        patterns_to_remove = [
            r'\bin\s+(english|hindi|telugu|kannada|tamil)\b',
            r'\b(english|hindi|telugu|kannada|tamil)\s+mein\b',
            r'\b(english|hindi|telugu|kannada|tamil)\s+lo\b',
            r'\b(english|hindi|telugu|kannada|tamil)\s+alli\b',
            r'\b(english|hindi|telugu|kannada|tamil)\s+il\b',
            r'\bexplain\s+in\s+\w+\b',
            r'\bsummarize\s+in\s+\w+\b',
        ]
        
        cleaned_text = text
        for pattern in patterns_to_remove:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE)
        
        # Clean up extra whitespace
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        
        return cleaned_text
    
    @staticmethod
    def get_language_name(language_code: str) -> str:
        """
        Get full language name from code.
        
        Args:
            language_code: Language code (e.g., 'en', 'hi')
            
        Returns:
            str: Full language name
        """
        language_map = {
            'en': 'English',
            'english': 'English',
            'hi': 'Hindi',
            'hindi': 'Hindi',
            'te': 'Telugu',
            'telugu': 'Telugu',
            'kn': 'Kannada',
            'kannada': 'Kannada',
            'ta': 'Tamil',
            'tamil': 'Tamil'
        }
        
        return language_map.get(language_code.lower(), 'English')
    
    @staticmethod
    def get_supported_languages() -> list[str]:
        """
        Get list of supported languages.
        
        Returns:
            list[str]: List of supported language names
        """
        return ['English', 'Hindi', 'Telugu', 'Kannada', 'Tamil']
    
    @staticmethod
    def format_language_list() -> str:
        """
        Format supported languages for display.
        
        Returns:
            str: Formatted language list
        """
        languages = LanguageDetector.get_supported_languages()
        return '\n'.join(f"• {lang}" for lang in languages)


def detect_language(text: str) -> str:
    """
    Convenience function to detect language.
    
    Args:
        text: The user's text input
        
    Returns:
        str: Detected language name
    """
    return LanguageDetector.detect_language(text)
