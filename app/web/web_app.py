"""
FastAPI web application for EYWA.
Provides a web interface for YouTube video summarization and Q&A.
"""

import logging
from typing import Optional
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import asyncio

from app.services.transcript_service import get_transcript_service
from app.services.summarizer_service import get_summarizer_service
from app.services.qa_service import get_qa_service
from app.services.language_detector import detect_language, LanguageDetector
from app.utils.validators import validate_youtube_url
from app.storage.session_store import get_session_store

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="EYWA - YouTube Summarizer",
    description="AI-powered YouTube video summarization and Q&A",
    version="1.0.0"
)

# Setup templates and static files
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Services
transcript_service = get_transcript_service()
summarizer_service = get_summarizer_service()
qa_service = get_qa_service()
session_store = get_session_store()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page."""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": "EYWA - YouTube Summarizer & Q&A",
            "languages": LanguageDetector.get_supported_languages()
        }
    )


@app.post("/api/summarize")
async def summarize_video(
    url: str = Form(...),
    language: str = Form(default="english")
):
    """
    API endpoint to summarize a YouTube video.
    
    Args:
        url: YouTube video URL
        language: Target language for summary
        
    Returns:
        JSON response with summary
    """
    try:
        # Validate URL
        is_valid, video_id, error_msg = validate_youtube_url(url)
        
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg or "Invalid YouTube URL")
        
        logger.info(f"Web request: Summarizing video {video_id} in {language}")
        
        # Fetch transcript
        transcript = await transcript_service.fetch_transcript(url)
        
        # Generate summary
        summary = await summarizer_service.generate_summary(
            transcript,
            language=language.lower()
        )
        
        # Format for web display
        summary_html = summarizer_service.format_summary_for_display(summary)
        
        # Generate suggested questions
        suggested_questions = await qa_service.generate_suggested_questions(
            transcript,
            num_questions=3,
            language=language.lower()
        )
        
        return JSONResponse({
            "success": True,
            "video_id": video_id,
            "summary": summary_html,
            "title": summary.title,
            "key_points": summary.key_points,
            "core_takeaway": summary.core_takeaway,
            "suggested_questions": suggested_questions,
            "language": language
        })
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error summarizing video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ask")
async def ask_question(
    video_id: str = Form(...),
    question: str = Form(...),
    url: str = Form(...),
    language: str = Form(default="english")
):
    """
    API endpoint to ask a question about a video.
    
    Args:
        video_id: YouTube video ID
        question: User's question
        url: YouTube video URL (to refetch if needed)
        language: Target language for answer
        
    Returns:
        JSON response with answer
    """
    try:
        if not question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        logger.info(f"Web request: Q&A for video {video_id}")
        
        # Detect language from question
        detected_lang = detect_language(question)
        if detected_lang != 'english':
            language = detected_lang
        
        # Check if we have the transcript in session (using video_id as user_id for web)
        # For web, we'll use a simple user_id based on video_id
        web_user_id = hash(video_id) % 1000000
        
        transcript = session_store.get_transcript(web_user_id)
        
        # If not in session, fetch it
        if not transcript or transcript.video_id != video_id:
            transcript = await transcript_service.fetch_transcript(url)
            session_store.set_transcript(web_user_id, transcript)
        
        # Generate answer
        answer = await qa_service.answer_question(
            question=question,
            transcript=transcript,
            language=language
        )
        
        # Format answer
        answer_html = qa_service.format_answer_for_display(answer)
        
        return JSONResponse({
            "success": True,
            "answer": answer.answer,
            "answer_html": answer_html,
            "is_found": answer.is_found,
            "language": language
        })
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error answering question: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "EYWA"}


@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    """Render the about page."""
    return templates.TemplateResponse(
        "about.html",
        {
            "request": request,
            "title": "About EYWA"
        }
    )


def create_web_app() -> FastAPI:
    """
    Factory function to create the web application.
    
    Returns:
        FastAPI: Configured FastAPI application
    """
    return app
