"""
Quick test script to verify EYWA bot functionality.
Tests the core components without running the full bot.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.config import get_settings
from app.core.openclaw_client import get_openclaw_client
from app.services.transcript_service import TranscriptService
from app.utils.validators import validate_youtube_url, extract_video_id


async def test_config():
    """Test configuration loading."""
    print("\n=== Testing Configuration ===")
    try:
        settings = get_settings()
        print(f"✓ Config loaded successfully")
        print(f"  Model: {settings.model_name}")
        print(f"  Base URL: {settings.openclaw_base_url}")
        print(f"  Max Tokens: {settings.max_tokens}")
        return True
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False


async def test_llm_connection():
    """Test LLM connection."""
    print("\n=== Testing LLM Connection ===")
    try:
        client = get_openclaw_client()
        is_healthy = await client.check_health()
        if is_healthy:
            print("✓ LLM connection successful")
            return True
        else:
            print("✗ LLM connection failed (health check returned False)")
            return False
    except Exception as e:
        print(f"✗ LLM connection test failed: {e}")
        return False


async def test_llm_generation():
    """Test LLM text generation."""
    print("\n=== Testing LLM Generation ===")
    try:
        client = get_openclaw_client()
        response = await client.generate(
            prompt="Say 'Hello from EYWA!' in exactly 5 words.",
            max_tokens=50
        )
        print(f"✓ LLM generation successful")
        print(f"  Response: {response[:100]}...")
        return True
    except Exception as e:
        print(f"✗ LLM generation test failed: {e}")
        return False


def test_youtube_validator():
    """Test YouTube URL validation."""
    print("\n=== Testing YouTube URL Validator ===")
    
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "invalid_url",
        "https://www.youtube.com/watch?v=abc123"
    ]
    
    try:
        for url in test_urls:
            is_valid = validate_youtube_url(url)
            video_id = extract_video_id(url) if is_valid else None
            status = "✓" if is_valid else "✗"
            print(f"  {status} {url[:50]:50s} -> {video_id or 'Invalid'}")
        return True
    except Exception as e:
        print(f"✗ Validator test failed: {e}")
        return False


async def test_transcript_service():
    """Test transcript fetching."""
    print("\n=== Testing Transcript Service ===")
    
    # Use a known short video with captions
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # "Me at the zoo" - first YouTube video
    
    try:
        service = TranscriptService()
        print(f"  Fetching transcript for test video...")
        transcript = await service.fetch_transcript(test_url)
        
        print(f"✓ Transcript fetched successfully")
        print(f"  Video ID: {transcript.video_id}")
        print(f"  Language: {transcript.language}")
        print(f"  Segments: {len(transcript.segments)}")
        print(f"  Duration: {transcript.duration:.1f}s")
        print(f"  Text length: {len(transcript.full_text)} chars")
        print(f"  First 100 chars: {transcript.full_text[:100]}...")
        return True
    except Exception as e:
        print(f"✗ Transcript test failed: {e}")
        return False


async def main():
    """Run all tests."""
    print("=" * 70)
    print("EYWA Bot - Component Testing")
    print("=" * 70)
    
    results = []
    
    # Run tests
    results.append(("Configuration", await test_config()))
    results.append(("LLM Connection", await test_llm_connection()))
    results.append(("LLM Generation", await test_llm_generation()))
    results.append(("URL Validator", test_youtube_validator()))
    results.append(("Transcript Service", await test_transcript_service()))
    
    # Print summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status:8s} {test_name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n🎉 All tests passed! EYWA is ready to run!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check errors above.")
    
    return passed == total


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
