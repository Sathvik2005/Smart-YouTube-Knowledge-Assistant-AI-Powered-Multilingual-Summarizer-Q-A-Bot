"""
Telegram bot handlers for processing user commands and messages.
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

from app.storage.session_store import get_session_store
from app.services.transcript_service import get_transcript_service
from app.services.summarizer_service import get_summarizer_service
from app.services.qa_service import get_qa_service
from app.services.quiz_service import get_quiz_service
from app.services.key_moments_service import get_key_moments_service
from app.services.language_detector import detect_language, LanguageDetector
from app.utils.validators import validate_youtube_url

logger = logging.getLogger(__name__)


class BotHandlers:
    """Handles all Telegram bot commands and messages."""
    
    def __init__(self):
        """Initialize bot handlers."""
        self.session_store = get_session_store()
        self.transcript_service = get_transcript_service()
        self.summarizer_service = get_summarizer_service()
        self.qa_service = get_qa_service()
        self.quiz_service = get_quiz_service()
        self.key_moments_service = get_key_moments_service()
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /start command.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        logger.info(f"User {user_id} started bot")
        
        welcome_message = f"""👋 Welcome to *EYWA*, {user_name}!

I'm your AI-powered YouTube video assistant with superpowers! 🚀

*Core Features:*
📝 *Summary Formats* - Quick, Detailed, or Bullet Points
💬 *Smart Q&A* - Ask anything about the video
🎯 *Key Moments* - Find highlights with timestamps
📊 *Video Stats* - Duration, word count, reading time
🎓 *Quiz Generator* - Test your knowledge
⭐ *Bookmarks* - Save your favorite videos
📜 *History* - Track all your summaries

*Quick Start:*
1️⃣ Send me any YouTube link
2️⃣ Choose summary format or get detailed analysis
3️⃣ Ask questions, generate quiz, find key moments
4️⃣ Bookmark great videos for later!

*Essential Commands:*
/help - Full command list
/formats - See all summary formats
/quiz - Generate quiz from current video
/moments - Extract key timestamps
/stats - Video statistics
/bookmark - Save current video
/history - View your summary history
/language - Change language
/clear - Start fresh

🌍 *Multilingual:* English, Hindi, Telugu, Kannada, Tamil

Send me a YouTube link to begin! 🎬"""
        
        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /help command.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        help_message = """📚 *EYWA Command Reference*

*📝 Summary Commands:*
/formats - View all summary format options
Send: "quick summary" - Fast 3-sentence overview
Send: "detailed summary" - Comprehensive analysis
Send: "bullet summary" - Clean bullet points

*🎯 Analysis Commands:*
/moments - Extract key highlights with timestamps
/stats - Get video statistics
/quiz [easy|medium|hard] - Generate quiz questions

*⭐ Management Commands:*
/bookmark - Save current video
/bookmarks - View all saved videos
/history - See your summary history
/unbookmark - Remove current video from bookmarks

*🌍 Language Commands:*
/language - View/change language settings
Supported: English, Hindi, Telugu, Kannada, Tamil

*🔧 Utility Commands:*
/clear - Clear current video and start fresh
/help - Show this help message
/start - Welcome screen

*💡 Pro Tips:*
• Type "quick summary" for TL;DR
• Ask follow-up questions naturally
• Use /moments to skip to interesting parts
• Use /quiz to test comprehension
• Bookmark videos you want to revisit
• View /stats for reading time estimates

*🎯 Example Usage:*
1. Send YouTube link
2. Type "bullet summary" or wait for standard
3. Ask "what are the main points?"
4. Type /quiz medium
5. Type /bookmark to save

Questions? Just ask! 😊"""
        
        await update.message.reply_text(
            help_message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /language command.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        user_id = update.effective_user.id
        current_language = self.session_store.get_language(user_id)
        
        message = f"""🌍 *Language Settings*

*Current Language:* {LanguageDetector.get_language_name(current_language)}

*Available Languages:*
{LanguageDetector.format_language_list()}

*To change language:*
Send your request with language specification:
• "Summarize in Hindi"
• "Explain in Telugu"

Or I'll detect from your query! 🎯"""
        
        await update.message.reply_text(
            message,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /clear command.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        user_id = update.effective_user.id
        self.session_store.clear_session(user_id)
        
        logger.info(f"Session cleared for user {user_id}")
        
        await update.message.reply_text(
            "✅ Video context cleared! Send a new YouTube link to start fresh.",
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def formats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /formats command."""
        message = """📋 *Summary Format Options*

*Available Formats:*

🚀 *Quick Summary*
• Ultra-concise 3-4 sentence overview
• Perfect for time-constrained users
• Command: Type "quick summary"

📝 *Standard Summary* (Default)
• Balanced detail with key points
• Includes title, main ideas, takeaway
• Automatically provided with video link

📚 *Detailed Summary*
• Comprehensive analysis
• Includes context, examples, implications
• Command: Type "detailed summary"

🎯 *Bullet Points*
• Clean 8-10 actionable points
• Easy to scan format
• Command: Type "bullet summary"

*How to Use:*
1. Send YouTube link
2. Type your preferred format
3. Or use default standard summary

Example: "Give me a quick summary" """
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def moments_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /moments command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.has_active_video():
            await update.message.reply_text(
                "⚠️ No active video. Send a YouTube link first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        await update.message.reply_text("🔍 Analyzing video for key moments... This may take a moment.")
        
        try:
            moments = await self.key_moments_service.extract_key_moments(session.transcript, num_moments=5)
            session.last_moments = moments
            
            formatted = self.key_moments_service.format_moments_for_display(moments, session.video_id)
            
            await update.message.reply_text(formatted, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Error extracting moments: {e}")
            await update.message.reply_text(
                f"❌ Failed to extract key moments: {str(e)}",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def quiz_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /quiz command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.has_active_video():
            await update.message.reply_text(
                "⚠️ No active video. Send a YouTube link first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Parse difficulty from args
        difficulty = "medium"
        if context.args and context.args[0].lower() in ["easy", "medium", "hard"]:
            difficulty = context.args[0].lower()
        
        await update.message.reply_text(f"🎓 Generating {difficulty} quiz... Please wait.")
        
        try:
            questions = await self.quiz_service.generate_quiz(session.transcript, num_questions=5, difficulty=difficulty)
            session.last_quiz = questions
            
            formatted = self.quiz_service.format_quiz_for_display(questions, show_answers=False)
            await update.message.reply_text(formatted, parse_mode=ParseMode.MARKDOWN)
            
            # Send answers separately
            await update.message.reply_text(
                "💡 *Want to see answers?* Type 'show answers'",
                parse_mode=ParseMode.MARKDOWN
            )
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            await update.message.reply_text(
                f"❌ Failed to generate quiz: {str(e)}",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.has_active_video():
            await update.message.reply_text(
                "⚠️ No active video. Send a YouTube link first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        transcript = session.transcript
        
        # Calculate statistics
        word_count = len(transcript.full_text.split())
        char_count = len(transcript.full_text)
        segment_count = len(transcript.segments)
        duration_mins = int(transcript.duration // 60)
        duration_secs = int(transcript.duration % 60)
        reading_time = int(word_count / 200)  # Average reading  speed: 200 wpm
        
        stats_message = f"""📊 *Video Statistics*

🎬 *Video ID:* `{transcript.video_id}`
⏱️ *Duration:* {duration_mins}m {duration_secs}s
📝 *Segments:* {segment_count}
📊 *Word Count:* {word_count:,}
🔤 *Character Count:* {char_count:,}
📖 *Est. Reading Time:* ~{reading_time} minutes
🌍 *Language:* {transcript.language.upper()}

💡 *Pro Tip:* Use /moments to find highlights or /quiz to test comprehension!"""
        
        await update.message.reply_text(stats_message, parse_mode=ParseMode.MARKDOWN)
    
    async def bookmark_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /bookmark command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.has_active_video():
            await update.message.reply_text(
                "⚠️ No active video. Send a YouTube link first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        if session.add_bookmark(session.video_id):
            await update.message.reply_text(
                f"⭐ Video bookmarked! Use /bookmarks to view all saved videos.",
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(
                "ℹ️ This video is already in your bookmarks.",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def bookmarks_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /bookmarks command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.bookmarks:
            await update.message.reply_text(
                "📭 No bookmarks yet. Use /bookmark to save videos!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        message = "⭐ *Your Bookmarked Videos:*\n\n"
        for i, video_id in enumerate(session.bookmarks[-10:], 1):  # Show last 10
            url = f"https://www.youtube.com/watch?v={video_id}"
            message += f"{i}. `{video_id}`\n   {url}\n\n"
        
        message += "💡 Click any link to rewatch or send it to me for a fresh summary!"
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /history command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        history = session.get_summary_history(limit=10)
        
        if not history:
            await update.message.reply_text(
                "📭 No summary history yet. Summarize some videos first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        message = "📜 *Your Recent Summaries:*\n\n"
        for i, summary in enumerate(reversed(history), 1):
            time_str = summary.timestamp.strftime("%b %d, %H:%M")
            message += f"{i}. *{summary.title or 'Untitled'}*\n"
            message += f"   🆔 `{summary.video_id}`\n"
            message += f"   📅 {time_str} • 🌍 {summary.language}\n\n"
        
        message += "💡 Send any video ID again to get a new summary!"
        
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
    
    async def unbookmark_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /unbookmark command."""
        user_id = update.effective_user.id
        session = self.session_store.get_session(user_id)
        
        if not session.has_active_video():
            await update.message.reply_text(
                "⚠️ No active video. Send a YouTube link first!",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        if session.remove_bookmark(session.video_id):
            await update.message.reply_text(
                "✅ Video removed from bookmarks.",
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            await update.message.reply_text(
                "ℹ️ This video is not in your bookmarks.",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle regular text messages.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        user_id = update.effective_user.id
        message_text = update.message.text.strip()
        
        logger.info(f"Message from user {user_id}: {message_text[:50]}...")
        
        # Store message in history
        self.session_store.add_to_history(user_id, "user", message_text)
        
        session = self.session_store.get_session(user_id)
        message_lower = message_text.lower()
        
        # Check for "show answers" command
        if "show answer" in message_lower and session.last_quiz:
            formatted = self.quiz_service.format_quiz_for_display(session.last_quiz, show_answers=True)
            await update.message.reply_text(formatted, parse_mode=ParseMode.MARKDOWN)
            return
        
        # Check for summary format requests
        if session.has_active_video():
            if any(keyword in message_lower for keyword in ["quick summary", "tl;dr", "tldr"]):
                await self._generate_formatted_summary(update, session, "quick")
                return
            elif "detailed summary" in message_lower:
                await self._generate_formatted_summary(update, session, "detailed")
                return
            elif any(keyword in message_lower for keyword in ["bullet summary", "bullet points", "bul lets"]):
                await self._generate_formatted_summary(update, session, "bullets")
                return
        
        # Check if message contains a YouTube URL
        is_valid, video_id, error_msg = validate_youtube_url(message_text)
        
        if is_valid:
            await self._handle_youtube_url(update, context, message_text)
        else:
            # Not a URL - treat as question
            await self._handle_question(update, context, message_text)
    
    async def _handle_youtube_url(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        url: str
    ):
        """
        Handle YouTube URL by fetching transcript and generating summary.
        
        Args:
            update: Telegram update object
            context: Telegram context
            url: YouTube URL
        """
        user_id = update.effective_user.id
        
        # Send processing message
        processing_msg = await update.message.reply_text(
            "🔄 Processing video... This may take a moment.\n\n"
            "⏳ Fetching transcript...",
            parse_mode=ParseMode.MARKDOWN
        )
        
        try:
            # Fetch transcript
            transcript = await self.transcript_service.fetch_transcript(url)
            
            await processing_msg.edit_text(
                "🔄 Processing video...\n\n"
                "✅ Transcript fetched\n"
                "⏳ Generating summary...",
                parse_mode=ParseMode.MARKDOWN
            )
            
            # Store transcript in session
            self.session_store.set_transcript(user_id, transcript)
            
            # Detect language preference
            language = self.session_store.get_language(user_id)
            
            # Generate summary
            summary = await self.summarizer_service.generate_summary(
                transcript,
                language=language
            )
            
            # Format summary
            summary_text = self.summarizer_service.format_summary_for_display(summary)
            
            # Store summary in session
            self.session_store.update_session(user_id, last_summary=summary_text)
            
            # Delete processing message
            await processing_msg.delete()
            
            # Send summary
            await update.message.reply_text(
                summary_text,
                parse_mode=ParseMode.MARKDOWN
            )
            
            # Send follow-up message
            await update.message.reply_text(
                "✨ *Summary generated!*\n\n"
                "You can now ask me questions about the video.\n"
                "Example: \"What are the main benefits discussed?\"\n\n"
                "💡 Tip: Specify language in your question for translated responses!",
                parse_mode=ParseMode.MARKDOWN
            )
            
            logger.info(f"Successfully processed video for user {user_id}")
        
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            
            await processing_msg.edit_text(
                f"❌ *Error processing video*\n\n"
                f"Reason: {str(e)}\n\n"
                f"Please try another video or check if:\n"
                f"• The video exists\n"
                f"• Captions/transcripts are available\n"
                f"• The URL is correct",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def _handle_question(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        question: str
    ):
        """
        Handle user question about the video.
        
        Args:
            update: Telegram update object
            context: Telegram context
            question: User's question
        """
        user_id = update.effective_user.id
        
        # Check if user has an active video
        if not self.session_store.has_active_video(user_id):
            await update.message.reply_text(
                "⚠️ *No video loaded*\n\n"
                "Please send a YouTube link first, then ask questions about it.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Detect language from question
        detected_language = detect_language(question)
        
        # Update language preference if detected
        if detected_language != 'english':
            self.session_store.set_language(user_id, detected_language)
        
        # Send typing indicator
        await update.message.chat.send_action("typing")
        
        try:
            # Get transcript
            transcript = self.session_store.get_transcript(user_id)
            
            if not transcript:
                raise Exception("Transcript not found in session")
            
            # Generate answer
            answer = await self.qa_service.answer_question(
                question=question,
                transcript=transcript,
                language=detected_language
            )
            
            # Format answer
            answer_text = self.qa_service.format_answer_for_display(answer)
            
            # Store in history
            self.session_store.add_to_history(user_id, "bot", answer_text)
            
            # Send answer
            await update.message.reply_text(
                answer_text,
                parse_mode=ParseMode.MARKDOWN
            )
            
            logger.info(f"Answered question for user {user_id}")
        
        except Exception as e:
            logger.error(f"Error answering question: {str(e)}")
            
            await update.message.reply_text(
                f"❌ *Error processing question*\n\n"
                f"Reason: {str(e)}\n\n"
                f"Please try rephrasing your question.",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def _generate_formatted_summary(self, update: Update, session, format_type: str):
        """Generate and send formatted summary."""
        format_names = {
            "quick": "Quick",
            "detailed": "Detailed",
            "bullets": "Bullet Points"
        }
        
        await update.message.reply_text(
            f"📝 Generating {format_names.get(format_type, format_type)} summary...",
            parse_mode=ParseMode.MARKDOWN
        )
        
        try:
            summary_text = await self.summarizer_service.generate_formatted_summary(
                session.transcript,
                format_type=format_type,
                language=session.language
            )
            
            # Add title based on format
            if format_type == "quick":
                header = "🚀 *Quick Summary (TL;DR)*\n\n"
            elif format_type == "detailed":
                header = "📚 *Detailed Analysis*\n\n"
            elif format_type == "bullets":
                header = "🎯 *Key Points*\n\n"
            else:
                header = ""
            
            formatted_message = header + summary_text
            
            # Store in history
            session.add_to_summary_history(
                video_id=session.video_id,
                title=None,
                url=f"https://www.youtube.com/watch?v={session.video_id}",
                summary=summary_text,
                language=session.language,
                format_type=format_type
            )
            
            await update.message.reply_text(formatted_message, parse_mode=ParseMode.MARKDOWN)
            
            logger.info(f"Generated {format_type} summary for user {update.effective_user.id}")
            
        except Exception as e:
            logger.error(f"Error generating formatted summary: {e}")
            await update.message.reply_text(
                f"❌ Failed to generate {format_type} summary: {str(e)}",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def error_handler(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ):
        """
        Handle errors in bot execution.
        
        Args:
            update: Telegram update object
            context: Telegram context
        """
        logger.error(f"Bot error: {context.error}", exc_info=context.error)
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ An unexpected error occurred. Please try again later.",
                parse_mode=ParseMode.MARKDOWN
            )


# Global handlers instance
_handlers: BotHandlers = None


def get_bot_handlers() -> BotHandlers:
    """
    Get or create the global bot handlers instance.
    
    Returns:
        BotHandlers: The bot handlers
    """
    global _handlers
    if _handlers is None:
        _handlers = BotHandlers()
    return _handlers
