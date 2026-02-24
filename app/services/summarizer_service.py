"""
Summarizer service for generating structured video summaries.
"""

import logging
from typing import Optional
from dataclasses import dataclass
from app.core.openclaw_client import get_openclaw_client
from app.services.transcript_service import Transcript

logger = logging.getLogger(__name__)


@dataclass
class Summary:
    """Represents a structured video summary."""
    title: str
    key_points: list[str]
    timestamps: list[dict]
    core_takeaway: str
    language: str


class SummarizerService:
    """Service for generating structured summaries from transcripts."""
    
    def __init__(self):
        """Initialize the summarizer service."""
        self.llm_client = get_openclaw_client()
    
    async def generate_summary(
        self,
        transcript: Transcript,
        language: str = "english",
        include_timestamps: bool = True
    ) -> Summary:
        """
        Generate a structured summary from a transcript.
        
        Args:
            transcript: The transcript to summarize
            language: Target language for the summary
            include_timestamps: Whether to include timestamps
            
        Returns:
            Summary: The generated summary
        """
        logger.info(f"Generating summary for video {transcript.video_id} in {language}")
        
        # Truncate transcript if too long (keep first ~8000 chars for context)
        transcript_text = transcript.full_text
        if len(transcript_text) > 8000:
            transcript_text = transcript_text[:8000] + "..."
            logger.info("Transcript truncated for summary generation")
        
        # Build the prompt
        prompt = self._build_summary_prompt(transcript_text, language, include_timestamps)
        
        # Generate summary using LLM
        try:
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=1500,
                temperature=0.7
            )
            
            # Parse the response into structured format
            summary = self._parse_summary_response(response, language)
            
            logger.info("Summary generated successfully")
            return summary
        
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            raise Exception(f"Failed to generate summary: {str(e)}")
    
    async def generate_formatted_summary(
        self,
        transcript: Transcript,
        format_type: str = "standard",
        language: str = "english"
    ) -> str:
        """
        Generate summary in different formats.
        
        Args:
            transcript: The transcript to summarize
            format_type: Type of summary (quick, detailed, bullets, standard)
            language: Target language
            
        Returns:
            Formatted summary string
        """
        logger.info(f"Generating {format_type} summary for video {transcript.video_id}")
        
        transcript_text = transcript.full_text[:8000] if len(transcript.full_text) > 8000 else transcript.full_text
        
        if format_type == "quick":
            prompt = f"""Summarize this video transcript in 3-4 sentences. Be VERY concise and capture only the essence:

{transcript_text}

Quick summary (3-4 sentences max):"""
            
        elif format_type == "detailed":
            prompt = f"""Create a comprehensive, detailed summary of this video transcript. Include:
- Main topic and context
- All key points with explanations
- Important details and examples
- Conclusion and implications

Transcript:
{transcript_text}

Detailed summary:"""
            
        elif format_type == "bullets":
            prompt = f"""Summarize this video in bullet points. Create 8-10 clear, actionable bullet points:

{transcript_text}

Bullet point summary:
•"""
        
        else:  # standard
            return ""  # Use the regular generate_summary method
        
        try:
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=1000 if format_type == "quick" else 2000,
                temperature=0.7
            )
            
            logger.info(f"{format_type.capitalize()} summary generated successfully")
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error generating {format_type} summary: {str(e)}")
            raise Exception(f"Failed to generate summary: {str(e)}")
    
    def _build_summary_prompt(
        self,
        transcript_text: str,
        language: str,
        include_timestamps: bool
    ) -> str:
        """Build the prompt for summary generation."""
        
        language_instruction = ""
        if language.lower() != "english":
            language_instruction = f"\nIMPORTANT: Generate the ENTIRE summary in {language.upper()} language."
        
        prompt = f"""You are an expert video content summarizer. Your task is to create a structured, insightful summary of the following video transcript.

TRANSCRIPT:
{transcript_text}

INSTRUCTIONS:
1. Create a concise, engaging title for the video (max 10 words)
2. Extract 5 key points or main ideas from the video
3. Identify the core takeaway or main message
4. Each key point should be clear and actionable
5. Focus on the most valuable information
6. Be concise but informative{language_instruction}

FORMAT YOUR RESPONSE EXACTLY AS FOLLOWS:

TITLE: [Your title here]

KEY POINTS:
1. [First key point]
2. [Second key point]
3. [Third key point]
4. [Fourth key point]
5. [Fifth key point]

CORE TAKEAWAY: [Main message in 1-2 sentences]

Generate the summary now:"""
        
        return prompt
    
    def _parse_summary_response(self, response: str, language: str) -> Summary:
        """Parse the LLM response into a Summary object."""
        
        lines = response.strip().split('\n')
        
        title = ""
        key_points = []
        core_takeaway = ""
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Detect sections
            if line.startswith("TITLE:"):
                title = line.replace("TITLE:", "").strip()
                current_section = "title"
            
            elif line.startswith("KEY POINTS:"):
                current_section = "key_points"
            
            elif line.startswith("CORE TAKEAWAY:"):
                core_takeaway = line.replace("CORE TAKEAWAY:", "").strip()
                current_section = "core_takeaway"
            
            # Parse content
            elif current_section == "key_points":
                # Remove numbering like "1.", "2.", etc.
                point = line.lstrip("1234567890.- ").strip()
                if point and len(key_points) < 5:
                    key_points.append(point)
            
            elif current_section == "core_takeaway" and not core_takeaway:
                core_takeaway = line
        
        # Fallback defaults
        if not title:
            title = "Video Summary"
        
        if not key_points:
            key_points = ["Summary generation in progress..."]
        
        if not core_takeaway:
            core_takeaway = "Please watch the video for complete insights."
        
        return Summary(
            title=title,
            key_points=key_points,
            timestamps=[],  # Timestamps can be added separately
            core_takeaway=core_takeaway,
            language=language
        )
    
    def format_summary_for_display(self, summary: Summary) -> str:
        """
        Format the summary for Telegram display.
        
        Args:
            summary: The summary to format
            
        Returns:
            str: Formatted summary text
        """
        output = []
        
        # Title with emoji
        output.append(f"🎥 *{summary.title}*\n")
        
        # Key points
        output.append("📌 *Key Points:*")
        for i, point in enumerate(summary.key_points, 1):
            output.append(f"{i}. {point}")
        
        output.append("")  # Empty line
        
        # Timestamps (if available)
        if summary.timestamps:
            output.append("⏱ *Important Timestamps:*")
            for ts in summary.timestamps[:5]:  # Show max 5
                output.append(f"• {ts['timestamp']} - {ts['text'][:50]}...")
            output.append("")
        
        # Core takeaway
        output.append(f"🧠 *Core Takeaway:*\n{summary.core_takeaway}")
        
        return '\n'.join(output)


# Global service instance
_service: Optional[SummarizerService] = None


def get_summarizer_service() -> SummarizerService:
    """
    Get or create the global summarizer service instance.
    
    Returns:
        SummarizerService: The summarizer service
    """
    global _service
    if _service is None:
        _service = SummarizerService()
    return _service
