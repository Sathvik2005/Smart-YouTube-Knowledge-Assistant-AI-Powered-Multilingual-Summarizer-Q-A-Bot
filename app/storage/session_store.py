"""
Session storage for managing user sessions and conversation context.
Stores transcript, chunks, language preferences, and conversation history.
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from app.services.transcript_service import Transcript

logger = logging.getLogger(__name__)


@dataclass
class VideoSummary:
    """Represents a saved video summary."""
    video_id: str
    title: Optional[str]
    url: str
    summary: str
    language: str
    timestamp: datetime
    format_type: str = "standard"  # standard, quick, detailed, bullets


@dataclass
class UserSession:
    """Represents a user session with conversation context."""
    user_id: int
    video_id: Optional[str] = None
    transcript: Optional[Transcript] = None
    chunks: List[str] = field(default_factory=list)
    language: str = "english"
    last_summary: Optional[str] = None
    last_quiz: Optional[List[Dict[str, Any]]] = None
    last_moments: Optional[List[Dict[str, Any]]] = None
    conversation_history: List[Dict[str, Any]] = field(default_factory=list)
    summary_history: List[VideoSummary] = field(default_factory=list)
    bookmarks: List[str] = field(default_factory=list)  # video_ids
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def update_timestamp(self):
        """Update the last updated timestamp."""
        self.updated_at = datetime.now()
    
    def add_to_history(self, role: str, content: str):
        """
        Add an entry to conversation history.
        
        Args:
            role: Role (user, bot)
            content: Message content
        """
        self.conversation_history.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
        self.update_timestamp()
    
    def clear_video_context(self):
        """Clear video-specific context."""
        self.video_id = None
        self.transcript = None
        self.chunks = []
        self.last_summary = None
        self.update_timestamp()
    
    def has_active_video(self) -> bool:
        """Check if there's an active video context."""
        return self.video_id is not None and self.transcript is not None
    
    def get_recent_history(self, num_messages: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent conversation history.
        
        Args:
            num_messages: Number of recent messages to retrieve
            
        Returns:
            List[Dict]: Recent conversation history
        """
        return self.conversation_history[-num_messages:]
    
    def add_bookmark(self, video_id: str) -> bool:
        """Add video to bookmarks."""
        if video_id not in self.bookmarks:
            self.bookmarks.append(video_id)
            self.update_timestamp()
            return True
        return False
    
    def remove_bookmark(self, video_id: str) -> bool:
        """Remove video from bookmarks."""
        if video_id in self.bookmarks:
            self.bookmarks.remove(video_id)
            self.update_timestamp()
            return True
        return False
    
    def is_bookmarked(self, video_id: str) -> bool:
        """Check if video is bookmarked."""
        return video_id in self.bookmarks
    
    def add_to_summary_history(self, video_id: str, title: Optional[str], url: str, 
                                summary: str, language: str, format_type: str = "standard"):
        """Add a summary to history."""
        video_summary = VideoSummary(
            video_id=video_id,
            title=title,
            url=url,
            summary=summary,
            language=language,
            timestamp=datetime.now(),
            format_type=format_type
        )
        self.summary_history.append(video_summary)
        # Keep only last 50 summaries
        if len(self.summary_history) > 50:
            self.summary_history = self.summary_history[-50:]
        self.update_timestamp()
    
    def get_summary_history(self, limit: int = 10) -> List[VideoSummary]:
        """Get recent summary history."""
        return self.summary_history[-limit:]


class SessionStore:
    """
    In-memory session store for managing user sessions.
    Designed to be easily replaceable with Redis or database storage.
    """
    
    def __init__(self):
        """Initialize the session store."""
        self._sessions: Dict[int, UserSession] = {}
        logger.info("Session store initialized")
    
    def get_session(self, user_id: int) -> UserSession:
        """
        Get or create a session for a user.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            UserSession: The user's session
        """
        if user_id not in self._sessions:
            logger.info(f"Creating new session for user {user_id}")
            self._sessions[user_id] = UserSession(user_id=user_id)
        else:
            self._sessions[user_id].update_timestamp()
        
        return self._sessions[user_id]
    
    def update_session(self, user_id: int, **kwargs):
        """
        Update session attributes.
        
        Args:
            user_id: Telegram user ID
            **kwargs: Attributes to update
        """
        session = self.get_session(user_id)
        
        for key, value in kwargs.items():
            if hasattr(session, key):
                setattr(session, key, value)
        
        session.update_timestamp()
        logger.info(f"Session updated for user {user_id}")
    
    def set_transcript(self, user_id: int, transcript: Transcript):
        """
        Store transcript for a user session.
        
        Args:
            user_id: Telegram user ID
            transcript: The video transcript
        """
        session = self.get_session(user_id)
        session.transcript = transcript
        session.video_id = transcript.video_id
        session.update_timestamp()
        logger.info(f"Transcript stored for user {user_id}, video {transcript.video_id}")
    
    def get_transcript(self, user_id: int) -> Optional[Transcript]:
        """
        Get transcript for a user session.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            Optional[Transcript]: The transcript if available
        """
        session = self.get_session(user_id)
        return session.transcript
    
    def set_chunks(self, user_id: int, chunks: List[str]):
        """
        Store text chunks for a user session.
        
        Args:
            user_id: Telegram user ID
            chunks: List of text chunks
        """
        session = self.get_session(user_id)
        session.chunks = chunks
        session.update_timestamp()
        logger.info(f"Stored {len(chunks)} chunks for user {user_id}")
    
    def get_chunks(self, user_id: int) -> List[str]:
        """
        Get chunks for a user session.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            List[str]: List of chunks
        """
        session = self.get_session(user_id)
        return session.chunks
    
    def set_language(self, user_id: int, language: str):
        """
        Set preferred language for a user.
        
        Args:
            user_id: Telegram user ID
            language: Language name
        """
        session = self.get_session(user_id)
        session.language = language
        session.update_timestamp()
        logger.info(f"Language set to {language} for user {user_id}")
    
    def get_language(self, user_id: int) -> str:
        """
        Get preferred language for a user.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            str: Language name
        """
        session = self.get_session(user_id)
        return session.language
    
    def clear_session(self, user_id: int):
        """
        Clear video context for a user session.
        
        Args:
            user_id: Telegram user ID
        """
        if user_id in self._sessions:
            self._sessions[user_id].clear_video_context()
            logger.info(f"Session cleared for user {user_id}")
    
    def delete_session(self, user_id: int):
        """
        Completely delete a user session.
        
        Args:
            user_id: Telegram user ID
        """
        if user_id in self._sessions:
            del self._sessions[user_id]
            logger.info(f"Session deleted for user {user_id}")
    
    def has_active_video(self, user_id: int) -> bool:
        """
        Check if user has an active video context.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            bool: True if active video context exists
        """
        if user_id not in self._sessions:
            return False
        
        return self._sessions[user_id].has_active_video()
    
    def add_to_history(self, user_id: int, role: str, content: str):
        """
        Add message to conversation history.
        
        Args:
            user_id: Telegram user ID
            role: Message role (user, bot)
            content: Message content
        """
        session = self.get_session(user_id)
        session.add_to_history(role, content)
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get statistics about active sessions.
        
        Returns:
            Dict: Session statistics
        """
        total_sessions = len(self._sessions)
        active_videos = sum(
            1 for session in self._sessions.values() 
            if session.has_active_video()
        )
        
        return {
            'total_sessions': total_sessions,
            'active_videos': active_videos,
            'users': list(self._sessions.keys())
        }
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """
        Clean up old inactive sessions.
        
        Args:
            max_age_hours: Maximum age of sessions to keep
        """
        from datetime import timedelta
        
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        users_to_delete = [
            user_id for user_id, session in self._sessions.items()
            if session.updated_at < cutoff_time
        ]
        
        for user_id in users_to_delete:
            del self._sessions[user_id]
        
        if users_to_delete:
            logger.info(f"Cleaned up {len(users_to_delete)} old sessions")


# Global session store instance
_store: Optional[SessionStore] = None


def get_session_store() -> SessionStore:
    """
    Get or create the global session store instance.
    
    Returns:
        SessionStore: The session store
    """
    global _store
    if _store is None:
        _store = SessionStore()
    return _store
