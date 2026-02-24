"""
Key moments extraction service for identifying important timestamps in videos.
"""

import logging
from typing import List, Dict, Any
from app.core.openclaw_client import get_openclaw_client
from app.services.transcript_service import Transcript

logger = logging.getLogger(__name__)


class KeyMomentsService:
    """Service for extracting key moments and highlights from videos."""
    
    def __init__(self):
        """Initialize the key moments service."""
        self.llm_client = get_openclaw_client()
    
    async def extract_key_moments(
        self,
        transcript: Transcript,
        num_moments: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Extract key moments from video transcript.
        
        Args:
            transcript: Video transcript with timestamps
            num_moments: Number of key moments to extract
            
        Returns:
            List of key moments with timestamps and descriptions
        """
        try:
            logger.info(f"Extracting {num_moments} key moments from video")
            
            # Prepare transcript with timestamps
            transcript_with_times = self._format_transcript_with_timestamps(transcript)
            
            # Prepare the prompt
            prompt = f"""Analyze the following video transcript with timestamps and identify the {num_moments} most important/interesting moments.

Transcript with timestamps:
{transcript_with_times[:4000]}

For each key moment, provide:
1. The timestamp (in format MM:SS or HH:MM:SS)
2. A brief title (5-10 words)
3. A short description (1-2 sentences)

Format your response EXACTLY like this:

1. [MM:SS] - Title Here
Description of what happens at this moment.

2. [MM:SS] - Another Title
Description of the second moment.

Identify the {num_moments} most important, interesting, or impactful moments."""

            # Generate key moments
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=1000,
                temperature=0.7
            )
            
            # Parse the response
            moments = self._parse_moments_response(response, transcript)
            
            logger.info(f"Successfully extracted {len(moments)} key moments")
            return moments
            
        except Exception as e:
            logger.error(f"Error extracting key moments: {str(e)}")
            raise Exception(f"Failed to extract key moments: {str(e)}")
    
    def _format_transcript_with_timestamps(self, transcript: Transcript) -> str:
        """Format transcript with timestamps for analysis."""
        lines = []
        for segment in transcript.segments[:100]:  # Limit to first 100 segments
            timestamp = self._format_timestamp(segment.start)
            lines.append(f"[{timestamp}] {segment.text}")
        return '\n'.join(lines)
    
    def _format_timestamp(self, seconds: float) -> str:
        """Convert seconds to MM:SS or HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    
    def _parse_timestamp(self, timestamp_str: str) -> float:
        """Parse timestamp string to seconds."""
        try:
            parts = timestamp_str.strip('[]').split(':')
            if len(parts) == 3:  # HH:MM:SS
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            elif len(parts) == 2:  # MM:SS
                return int(parts[0]) * 60 + int(parts[1])
            else:
                return 0.0
        except:
            return 0.0
    
    def _parse_moments_response(self, response: str, transcript: Transcript) -> List[Dict[str, Any]]:
        """Parse LLM response into structured key moments."""
        moments = []
        lines = response.strip().split('\n')
        
        current_moment = {}
        
        for line in lines:
            line = line.strip()
            
            # Look for numbered moments with timestamps
            if line and line[0].isdigit() and '.' in line[:3] and '[' in line:
                # Save previous moment if exists
                if current_moment.get('title'):
                    moments.append(current_moment)
                
                # Parse new moment
                try:
                    # Extract timestamp
                    timestamp_start = line.index('[')
                    timestamp_end = line.index(']')
                    timestamp_str = line[timestamp_start+1:timestamp_end]
                    
                    # Extract title
                    title_start = timestamp_end + 1
                    title = line[title_start:].strip(' -').strip()
                    
                    current_moment = {
                        'timestamp': timestamp_str,
                        'seconds': self._parse_timestamp(timestamp_str),
                        'title': title,
                        'description': ''
                    }
                except:
                    continue
            
            # Description line (not numbered, not empty)
            elif line and current_moment.get('title') and not line[0].isdigit():
                current_moment['description'] = line
        
        # Add last moment
        if current_moment.get('title'):
            moments.append(current_moment)
        
        return moments
    
    def format_moments_for_display(self, moments: List[Dict[str, Any]], video_id: str) -> str:
        """
        Format key moments for display.
        
        Args:
            moments: List of key moments
            video_id: YouTube video ID for generating links
            
        Returns:
            Formatted moments string
        """
        if not moments:
            return "No key moments found."
        
        output = ["⏱️ *Key Moments & Highlights:*\n"]
        
        for i, moment in enumerate(moments, 1):
            timestamp = moment['timestamp']
            title = moment['title']
            description = moment.get('description', '')
            seconds = moment.get('seconds', 0)
            
            # Create YouTube link with timestamp
            yt_link = f"https://www.youtube.com/watch?v={video_id}&t={int(seconds)}s"
            
            output.append(f"{i}. 🎯 *{timestamp}* - {title}")
            output.append(f"   {description}")
            output.append(f"   [Watch here]({yt_link})")
            output.append("")
        
        return '\n'.join(output)


# Global service instance
_service = None


def get_key_moments_service() -> KeyMomentsService:
    """Get or create the global key moments service instance."""
    global _service
    if _service is None:
        _service = KeyMomentsService()
    return _service
