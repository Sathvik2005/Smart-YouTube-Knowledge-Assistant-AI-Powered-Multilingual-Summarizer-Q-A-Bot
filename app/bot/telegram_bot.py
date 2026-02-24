"""
Main Telegram bot setup and initialization.
"""

import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters
)

from app.core.config import get_settings
from app.bot.handlers import get_bot_handlers

logger = logging.getLogger(__name__)


class EYWABot:
    """EYWA Telegram Bot - YouTube Summarizer & Q&A Assistant."""
    
    def __init__(self):
        """Initialize the bot."""
        self.settings = get_settings()
        self.handlers = get_bot_handlers()
        self.application = None
    
    def setup(self):
        """
        Set up the bot with handlers and configurations.
        
        Returns:
            Application: Configured bot application
        """
        logger.info("Setting up EYWA bot...")
        
        # Create application
        self.application = (
            Application.builder()
            .token(self.settings.telegram_bot_token)
            .build()
        )
        
        # Add command handlers
        self.application.add_handler(
            CommandHandler("start", self.handlers.start_command)
        )
        self.application.add_handler(
            CommandHandler("help", self.handlers.help_command)
        )
        self.application.add_handler(
            CommandHandler("language", self.handlers.language_command)
        )
        self.application.add_handler(
            CommandHandler("clear", self.handlers.clear_command)
        )
        self.application.add_handler(
            CommandHandler("formats", self.handlers.formats_command)
        )
        self.application.add_handler(
            CommandHandler("moments", self.handlers.moments_command)
        )
        self.application.add_handler(
            CommandHandler("quiz", self.handlers.quiz_command)
        )
        self.application.add_handler(
            CommandHandler("stats", self.handlers.stats_command)
        )
        self.application.add_handler(
            CommandHandler("bookmark", self.handlers.bookmark_command)
        )
        self.application.add_handler(
            CommandHandler("bookmarks", self.handlers.bookmarks_command)
        )
        self.application.add_handler(
            CommandHandler("history", self.handlers.history_command)
        )
        self.application.add_handler(
            CommandHandler("unbookmark", self.handlers.unbookmark_command)
        )
        
        # Add message handler for regular text
        self.application.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                self.handlers.handle_message
            )
        )
        
        # Add error handler
        self.application.add_error_handler(self.handlers.error_handler)
        
        logger.info("Bot handlers registered successfully")
        
        return self.application
    
    async def start(self):
        """Start the bot."""
        if not self.application:
            self.setup()
        
        logger.info("Starting EYWA bot...")
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("EYWA bot is running!")
    
    async def stop(self):
        """Stop the bot gracefully."""
        if self.application:
            logger.info("Stopping EYWA bot...")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            logger.info("EYWA bot stopped")
    
    def run(self):
        """
        Run the bot (blocking).
        This is the main entry point for running the bot.
        """
        if not self.application:
            self.setup()
        
        logger.info("Starting EYWA Telegram Bot...")
        logger.info(f"Model: {self.settings.model_name}")
        logger.info(f"OpenClaw URL: {self.settings.openclaw_base_url}")
        
        # Run the bot
        self.application.run_polling(
            allowed_updates=["message"],
            drop_pending_updates=True
        )


def create_bot() -> EYWABot:
    """
    Factory function to create a bot instance.
    
    Returns:
        EYWABot: Configured bot instance
    """
    return EYWABot()
