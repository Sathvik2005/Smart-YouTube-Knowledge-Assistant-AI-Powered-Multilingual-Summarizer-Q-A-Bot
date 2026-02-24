"""
EYWA - Telegram YouTube Summarizer & Q&A Bot
Main entry point for the application.
Runs both Telegram bot and web interface.
"""

import asyncio
import logging
import sys
from pathlib import Path
import uvicorn
import threading

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.config import get_settings
from app.core.openclaw_client import get_openclaw_client
from app.bot.telegram_bot import create_bot
from app.web.web_app import create_web_app


def setup_logging():
    """Configure logging for the application."""
    settings = get_settings()
    
    # Configure logging format
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Set log level
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        format=log_format,
        level=log_level,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('eywa_bot.log')
        ]
    )
    
    # Reduce noise from libraries
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.WARNING)
    logging.getLogger('httpcore').setLevel(logging.WARNING)


async def check_openclaw_connection():
    """
    Check if OpenClaw service is reachable.
    
    Returns:
        bool: True if service is healthy
    """
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Checking OpenClaw connection...")
        client = get_openclaw_client()
        is_healthy = await client.check_health()
        
        if is_healthy:
            logger.info("OpenClaw service is reachable")
            return True
        else:
            logger.warning("OpenClaw service is not responding properly")
            return False
    
    except Exception as e:
        logger.error(f"Failed to connect to OpenClaw: {str(e)}")
        return False


def print_banner():
    """Print application banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   ███████╗██╗   ██╗██╗    ██╗ █████╗                    ║
    ║   ██╔════╝╚██╗ ██╔╝██║    ██║██╔══██╗                   ║
    ║   █████╗   ╚████╔╝ ██║ █╗ ██║███████║                   ║
    ║   ██╔══╝    ╚██╔╝  ██║███╗██║██╔══██║                   ║
    ║   ███████╗   ██║   ╚███╔███╔╝██║  ██║                   ║
    ║   ╚══════╝   ╚═╝    ╚══╝╚══╝ ╚═╝  ╚═╝                   ║
    ║                                                           ║
    ║        Telegram YouTube Summarizer & Q&A Bot             ║
    ║              Your AI Research Assistant                  ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_config_info():
    """Print configuration information."""
    settings = get_settings()
    
    print("\n📋 Configuration:")
    print(f"  • Model: {settings.model_name}")
    print(f"  • OpenClaw URL: {settings.openclaw_base_url}")
    print(f"  • Max Tokens: {settings.max_tokens}")
    print(f"  • Temperature: {settings.temperature}")
    print(f"  • Log Level: {settings.log_level}")
    print(f"  • Debug Mode: {settings.debug}")
    print()


def run_web_server():
    """Run the FastAPI web server in a separate thread."""
    settings = get_settings()
    web_app = create_web_app()
    
    uvicorn.run(
        web_app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )


def main():
    """Main entry point."""
    # Print banner
    print_banner()
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("Starting EYWA - Telegram YouTube Summarizer & Q&A Bot")
    logger.info("=" * 60)
    
    try:
        # Load and validate configuration
        settings = get_settings()
        print_config_info()
        
        # Optional: Check OpenClaw connection
        # (Skipped to avoid event loop conflicts - will check during first API call)
        logger.info("Pre-flight checks: Skipped (will verify on first API call)")

        
        # Ask user which mode to run
        print("\n" + "=" * 60)
        print("Choose mode:")
        print("1. Telegram Bot only")
        print("2. Web Interface only")
        print("3. Both (Telegram Bot + Web Interface)")
        print("=" * 60)
        
        mode = input("Enter mode (1/2/3) [default: 3]: ").strip() or "3"
        
        print("\n" + "=" * 60)
        
        if mode == "1":
            # Run Telegram bot only
            logger.info("Initializing Telegram bot...")
            bot = create_bot()
            
            logger.info("All systems ready!")
            logger.info("Starting Telegram bot... Press Ctrl+C to stop")
            print("✅ EYWA Telegram Bot is now running!")
            print("=" * 60 + "\n")
            
            bot.run()
        
        elif mode == "2":
            # Run web server only
            logger.info("Initializing web server...")
            
            logger.info("All systems ready!")
            logger.info("Starting web server... Press Ctrl+C to stop")
            print("✅ EYWA Web Interface is now running!")
            print("🌐 Open http://localhost:8000 in your browser")
            print("=" * 60 + "\n")
            
            run_web_server()
        
        else:
            # Run both
            logger.info("Initializing Telegram bot and web server...")
            
            # Start web server in a separate thread
            web_thread = threading.Thread(target=run_web_server, daemon=True)
            web_thread.start()
            
            # Give web server time to start
            import time
            time.sleep(2)
            
            logger.info("All systems ready!")
            logger.info("Starting both services... Press Ctrl+C to stop")
            print("✅ EYWA is now running!")
            print("📱 Telegram Bot: Active")
            print("🌐 Web Interface: http://localhost:8000")
            print("=" * 60 + "\n")
            
            # Run Telegram bot (blocking)
            bot = create_bot()
            bot.run()
    
    except KeyboardInterrupt:
        logger.info("\nReceived stop signal (Ctrl+C)")
        logger.info("Shutting down gracefully...")
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)
    
    finally:
        logger.info("=" * 60)
        logger.info("EYWA shut down complete")
        logger.info("=" * 60)


if __name__ == "__main__":
    main()
