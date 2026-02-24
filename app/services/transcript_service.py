"""
Transcript service for fetching YouTube video transcripts.
"""

import logging
from typing import Optional, Dict, List
from dataclasses import dataclass
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable
)
from app.utils.validators import extract_video_id

logger = logging.getLogger(__name__)


@dataclass
class TranscriptSegment:
    """Represents a single transcript segment."""
    text: str
    start: float
    duration: float


@dataclass
class Transcript:
    """Represents a complete video transcript."""
    video_id: str
    title: Optional[str]
    segments: List[TranscriptSegment]
    full_text: str
    language: str
    duration: float
    
    def get_text_at_timestamp(self, timestamp: float, context_window: int = 30) -> str:
        """
        Get transcript text around a specific timestamp.
        
        Args:
            timestamp: The timestamp in seconds
            context_window: Window size in seconds
            
        Returns:
            str: Text around the timestamp
        """
        relevant_segments = []
        
        for segment in self.segments:
            if abs(segment.start - timestamp) <= context_window:
                relevant_segments.append(segment.text)
        
        return ' '.join(relevant_segments)


class TranscriptService:
    """Service for fetching and processing YouTube transcripts."""
    
    def __init__(self):
        """Initialize the transcript service."""
        pass
    
    async def fetch_transcript(
        self,
        url: str,
        languages: List[str] = None
    ) -> Transcript:
        """
        Fetch transcript for a YouTube video.
        
        Args:
            url: The YouTube video URL
            languages: Preferred languages (default: ['en'])
            
        Returns:
            Transcript: The video transcript
            
        Raises:
            ValueError: If URL is invalid
            Exception: If transcript cannot be fetched
        """
        # Extract video ID
        video_id = extract_video_id(url)
        
        if not video_id:
            raise ValueError("Invalid YouTube URL")
        
        # Set default languages
        if languages is None:
            languages = ['en', 'hi', 'te', 'ta', 'kn']
        
        try:
            logger.info(f"Fetching transcript for video: {video_id}")
            
            # Create API instance
            api = YouTubeTranscriptApi()
            
            # Try to fetch transcript in preferred languages
            fetched = None
            found_language = None
            
            # Try fetching with preferred languages
            try:
                logger.info(f"Trying to fetch transcript with languages: {languages}")
                fetched = api.fetch(video_id, languages=languages)
                found_language = fetched.language_code
                logger.info(f"Found transcript in language: {found_language}")
            except NoTranscriptFound:
                # If no transcript found in preferred languages, try English as fallback
                try:
                    logger.info("Trying English as fallback")
                    fetched = api.fetch(video_id, languages=['en'])
                    found_language = 'en'
                except:
                    # Try without language specification (get any available)
                    logger.info("Trying to get any available transcript")
                    fetched = api.fetch(video_id)
                    found_language = 'auto'
            
            if not fetched or not fetched.snippets:
                raise Exception("No transcripts available for this video")
            
            # Convert snippets to transcript data format
            transcript_data = [
                {
                    'text': snippet.text,
                    'start': snippet.start,
                    'duration': snippet.duration
                }
                for snippet in fetched.snippets
            ]
            
            # Process segments
            segments = []
            full_text_parts = []
            total_duration = 0
            
            for entry in transcript_data:
                segment = TranscriptSegment(
                    text=entry['text'],
                    start=entry['start'],
                    duration=entry['duration']
                )
                segments.append(segment)
                full_text_parts.append(entry['text'])
                total_duration = max(total_duration, entry['start'] + entry['duration'])
            
            # Combine full text
            full_text = ' '.join(full_text_parts)
            
            # Create transcript object
            result = Transcript(
                video_id=video_id,
                title=None,  # Title would need separate API call
                segments=segments,
                full_text=full_text,
                language=found_language,
                duration=total_duration
            )
            
            logger.info(f"Successfully fetched transcript: {len(segments)} segments, {len(full_text)} characters")
            
            return result
        
        except TranscriptsDisabled:
            raise Exception("Transcripts are disabled for this video")
        
        except VideoUnavailable:
            raise Exception("Video is unavailable or does not exist")
        
        except NoTranscriptFound:
            raise Exception("No transcript found for this video in the requested languages")
        
        except Exception as e:
            logger.error(f"Error fetching transcript: {str(e)}")
            raise Exception(f"Failed to fetch transcript: {str(e)}")
    
    def format_transcript_with_timestamps(
        self,
        transcript: Transcript,
        max_segments: int = None
    ) -> str:
        """
        Format transcript with timestamps for display.
        
        Args:
            transcript: The transcript to format
            max_segments: Maximum number of segments to include
            
        Returns:
            str: Formatted transcript with timestamps
        """
        lines = []
        segments = transcript.segments[:max_segments] if max_segments else transcript.segments
        
        for segment in segments:
            minutes = int(segment.start // 60)
            seconds = int(segment.start % 60)
            timestamp = f"[{minutes:02d}:{seconds:02d}]"
            lines.append(f"{timestamp} {segment.text}")
        
        return '\n'.join(lines)
    
    def extract_key_timestamps(
        self,
        transcript: Transcript,
        num_timestamps: int = 5
    ) -> List[Dict[str, any]]:
        """
        Extract key timestamps from transcript.
        This is a simple implementation that takes evenly spaced segments.
        
        Args:
            transcript: The transcript
            num_timestamps: Number of timestamps to extract
            
        Returns:
            List[Dict]: List of timestamp information
        """
        if not transcript.segments:
            return []
        
        total_segments = len(transcript.segments)
        step = max(1, total_segments // num_timestamps)
        
        key_timestamps = []
        
        for i in range(0, total_segments, step):
            if len(key_timestamps) >= num_timestamps:
                break
            
            segment = transcript.segments[i]
            minutes = int(segment.start // 60)
            seconds = int(segment.start % 60)
            
            key_timestamps.append({
                'timestamp': f"{minutes:02d}:{seconds:02d}",
                'time_seconds': segment.start,
                'text': segment.text[:100]  # First 100 chars
            })
        
        return key_timestamps


# Global service instance
_service: Optional[TranscriptService] = None


def get_transcript_service() -> TranscriptService:
    """
    Get or create the global transcript service instance.
    
    Returns:
        TranscriptService: The transcript service
    """
    global _service
    if _service is None:
        _service = TranscriptService()
    return _service
