"""
Validation utilities for URLs, inputs, and data.
"""

import re
import logging
from typing import Optional, Tuple
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)


class YouTubeValidator:
    """Validates and extracts information from YouTube URLs."""
    
    # YouTube URL patterns - supports all common formats including live streams
    YOUTUBE_PATTERNS = [
        # Standard watch URL with optional query params: youtube.com/watch?v=VIDEO_ID or youtube.com/watch?v=VIDEO_ID&si=...
        r'(?:https?://)?(?:(?:www|m)\.)?youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
        # Short URL: youtu.be/VIDEO_ID or youtu.be/VIDEO_ID?si=...
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
        # Live streams: youtube.com/live/VIDEO_ID or youtube.com/live/VIDEO_ID?si=...
        r'(?:https?://)?(?:(?:www|m)\.)?youtube\.com/live/([a-zA-Z0-9_-]{11})',
        # Embed URL: youtube.com/embed/VIDEO_ID
        r'(?:https?://)?(?:(?:www|m)\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
        # Old format: youtube.com/v/VIDEO_ID
        r'(?:https?://)?(?:(?:www|m)\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})',
    ]
    
    @staticmethod
    def is_valid_youtube_url(url: str) -> bool:
        """
        Check if the given URL is a valid YouTube URL.
        
        Args:
            url: The URL to validate
            
        Returns:
            bool: True if valid YouTube URL, False otherwise
        """
        if not url:
            return False
        
        for pattern in YouTubeValidator.YOUTUBE_PATTERNS:
            if re.match(pattern, url.strip()):
                return True
        
        return False
    
    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """
        Extract video ID from YouTube URL.
        
        Args:
            url: The YouTube URL
            
        Returns:
            Optional[str]: Video ID if found, None otherwise
        """
        if not url:
            return None
        
        url = url.strip()
        
        # Try regex patterns
        for pattern in YouTubeValidator.YOUTUBE_PATTERNS:
            match = re.match(pattern, url)
            if match:
                return match.group(1)
        
        # Try parsing as URL
        try:
            parsed = urlparse(url)
            
            # Check query parameters
            if parsed.query:
                query_params = parse_qs(parsed.query)
                if 'v' in query_params:
                    video_id = query_params['v'][0]
                    if len(video_id) == 11:
                        return video_id
            
            # Check path for embed/v format
            path_parts = parsed.path.split('/')
            for part in path_parts:
                if len(part) == 11 and re.match(r'^[a-zA-Z0-9_-]{11}$', part):
                    return part
        
        except Exception as e:
            logger.error(f"Error parsing URL: {str(e)}")
        
        return None
    
    @staticmethod
    def validate_and_extract(url: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Validate URL and extract video ID.
        
        Args:
            url: The URL to validate
            
        Returns:
            Tuple[bool, Optional[str], Optional[str]]: 
                (is_valid, video_id, error_message)
        """
        if not url:
            return False, None, "URL is empty"
        
        if not YouTubeValidator.is_valid_youtube_url(url):
            return False, None, "Invalid YouTube URL format"
        
        video_id = YouTubeValidator.extract_video_id(url)
        
        if not video_id:
            return False, None, "Could not extract video ID from URL"
        
        return True, video_id, None


class InputValidator:
    """Validates user inputs."""
    
    @staticmethod
    def sanitize_text(text: str, max_length: int = 5000) -> str:
        """
        Sanitize user input text.
        
        Args:
            text: The text to sanitize
            max_length: Maximum allowed length
            
        Returns:
            str: Sanitized text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length]
        
        return text
    
    @staticmethod
    def is_valid_language(language: str) -> bool:
        """
        Check if the language is supported.
        
        Args:
            language: The language code or name
            
        Returns:
            bool: True if supported, False otherwise
        """
        supported_languages = {
            'english', 'en',
            'hindi', 'hi',
            'telugu', 'te',
            'kannada', 'kn',
            'tamil', 'ta'
        }
        
        return language.lower() in supported_languages
    
    @staticmethod
    def normalize_language(language: str) -> str:
        """
        Normalize language input to standard form.
        
        Args:
            language: The language input
            
        Returns:
            str: Normalized language name
        """
        language_map = {
            'en': 'english',
            'english': 'english',
            'hi': 'hindi',
            'hindi': 'hindi',
            'te': 'telugu',
            'telugu': 'telugu',
            'kn': 'kannada',
            'kannada': 'kannada',
            'ta': 'tamil',
            'tamil': 'tamil'
        }
        
        return language_map.get(language.lower(), 'english')


def validate_youtube_url(url: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Convenience function to validate YouTube URL.
    
    Args:
        url: The URL to validate
        
    Returns:
        Tuple[bool, Optional[str], Optional[str]]: 
            (is_valid, video_id, error_message)
    """
    return YouTubeValidator.validate_and_extract(url)


def extract_video_id(url: str) -> Optional[str]:
    """
    Convenience function to extract video ID.
    
    Args:
        url: The YouTube URL
        
    Returns:
        Optional[str]: Video ID if found, None otherwise
    """
    return YouTubeValidator.extract_video_id(url)
