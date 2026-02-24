"""
Test script to verify all YouTube URL formats are supported.
"""

from app.utils.validators import YouTubeValidator, validate_youtube_url, extract_video_id

def test_url_formats():
    """Test various YouTube URL formats."""
    
    test_cases = [
        # Format: (url, expected_video_id, description)
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", "Standard watch URL"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ", "Short URL"),
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123", "dQw4w9WgXcQ", "Watch URL with si parameter"),
        ("https://www.youtube.com/live/g9W7uh_Jfxs?si=myyBjr_NU6wHxhGN", "g9W7uh_Jfxs", "Live stream URL with si parameter"),
        ("https://www.youtube.com/live/dQw4w9WgXcQ", "dQw4w9WgXcQ", "Live stream URL without parameters"),
        ("https://m.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", "Mobile watch URL"),
        ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ", "Embed URL"),
        ("https://www.youtube.com/v/dQw4w9WgXcQ", "dQw4w9WgXcQ", "Old v format"),
        ("https://youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", "Without www"),
        ("http://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", "HTTP instead of HTTPS"),
        ("www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", "Without protocol"),
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s", "dQw4w9WgXcQ", "With timestamp parameter"),
    ]
    
    print("=" * 80)
    print("Testing YouTube URL Format Support")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for url, expected_id, description in test_cases:
        print(f"\n{description}")
        print(f"URL: {url}")
        
        # Test validation
        is_valid, video_id, error_msg = validate_youtube_url(url)
        
        if is_valid and video_id == expected_id:
            print(f"✅ PASSED - Video ID: {video_id}")
            passed += 1
        else:
            print(f"❌ FAILED")
            print(f"   Expected: {expected_id}")
            print(f"   Got: {video_id}")
            if error_msg:
                print(f"   Error: {error_msg}")
            failed += 1
    
    print("\n" + "=" * 80)
    print(f"Results: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("=" * 80)
    
    return failed == 0

if __name__ == "__main__":
    success = test_url_formats()
    exit(0 if success else 1)
