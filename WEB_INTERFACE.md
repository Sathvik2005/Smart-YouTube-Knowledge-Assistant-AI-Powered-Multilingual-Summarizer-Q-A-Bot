# EYWA Web Interface Guide

## Overview

EYWA now includes a beautiful, modern web interface alongside the Telegram bot. The web UI provides an alternative way to interact with EYWA's powerful video summarization and Q&A features.

## Features

### 🎨 Modern UI
- Clean, responsive design that works on desktop and mobile
- Gradient headers and smooth animations
- Real-time loading states and progress indicators

### 🎯 Core Functionality
- **Video Summarization**: Paste a YouTube URL and get instant summaries
- **Interactive Q&A**: Ask questions about video content
- **Suggested Questions**: AI-generated questions to explore the video
- **Multilingual Support**: Choose from 5 languages (English, Hindi, Telugu, Kannada, Tamil)

### 📱 Responsive Design
- Works perfectly on mobile, tablet, and desktop
- Touch-friendly interface
- Adaptive layouts

## Getting Started

### 1. Start the Web Server

You have three options when running EYWA:

```bash
python main.py
```

Then choose:
- **Option 1**: Telegram Bot only
- **Option 2**: Web Interface only ⭐
- **Option 3**: Both (recommended)

### 2. Access the Web Interface

Once started, open your browser and navigate to:

```
http://localhost:8000
```

Or if running on a server:

```
http://your-server-ip:8000
```

## Using the Web Interface

### Step 1: Paste YouTube URL

1. On the home page, find the "YouTube Video URL" input field
2. Paste any public YouTube video URL
3. Select your preferred language for the summary
4. Click "Generate Summary"

**Supported URL Formats:**
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`

### Step 2: View Summary

After processing (typically 10-30 seconds), you'll see:

- **🎥 Video Title**: AI-generated concise title
- **📌 Key Points**: 5 main takeaways from the video
- **🧠 Core Takeaway**: The essential message in 1-2 sentences

### Step 3: Ask Questions

Below the summary, you'll find:

1. **Suggested Questions**: Click any to ask automatically
2. **Question Input**: Type your own questions
3. **Instant Answers**: Get responses based strictly on video content

### Step 4: Multi-Language Support

Want the summary or answers in a different language?

- Select language from the dropdown before summarizing
- Or mention language in your question: "Explain in Hindi"

## API Endpoints

The web interface is powered by FastAPI. You can also use these endpoints programmatically:

### POST `/api/summarize`

Generate a video summary.

**Request:**
```bash
curl -X POST http://localhost:8000/api/summarize \
  -F "url=https://youtube.com/watch?v=VIDEO_ID" \
  -F "language=english"
```

**Response:**
```json
{
  "success": true,
  "video_id": "VIDEO_ID",
  "title": "Video Title",
  "key_points": ["Point 1", "Point 2", ...],
  "core_takeaway": "Main message",
  "suggested_questions": ["Question 1", ...],
  "language": "english"
}
```

### POST `/api/ask`

Ask a question about a video.

**Request:**
```bash
curl -X POST http://localhost:8000/api/ask \
  -F "video_id=VIDEO_ID" \
  -F "question=What is the main topic?" \
  -F "url=https://youtube.com/watch?v=VIDEO_ID" \
  -F "language=english"
```

**Response:**
```json
{
  "success": true,
  "answer": "The main topic is...",
  "is_found": true,
  "language": "english"
}
```

### GET `/api/health`

Check if the service is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "EYWA"
}
```

## Customization

### Change Port

Edit `.env` file:

```env
WEB_HOST=0.0.0.0
WEB_PORT=8080  # Change to your preferred port
```

### Styling

All styles are in:
```
app/web/static/css/style.css
```

CSS variables at the top make it easy to customize colors:

```css
:root {
    --primary-color: #6366f1;  /* Change primary color */
    --secondary-color: #8b5cf6;
    /* ... more variables */
}
```

### Templates

HTML templates are in:
```
app/web/templates/
  ├── index.html     # Home page
  └── about.html     # About page
```

## Deployment

### Production Deployment

For production, use a proper ASGI server:

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn app.web.web_app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.web.web_app:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t eywa-web .
docker run -p 8000:8000 eywa-web
```

### Nginx Reverse Proxy

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## Troubleshooting

### Port Already in Use

```bash
# On Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# On Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Web UI Not Loading

1. Check if server is running: `curl http://localhost:8000/api/health`
2. Verify FirewallExternal firewall settings
3. Check console logs for errors

### Static Files Not Loading

Make sure the directory structure is correct:

```
app/web/
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── templates/
    ├── index.html
    └── about.html
```

### Cross-Origin Issues

If accessing from a different domain, add CORS middleware:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Browser Compatibility

Tested and working on:
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## Performance

- **Video Summary**: 10-30 seconds (depends on video length)
- **Q&A Response**: 3-10 seconds
- **Concurrent Users**: Supports multiple users simultaneously
- **Memory Usage**: ~300-500 MB (depends on session data)

## Security Considerations

### For Production:

1. **HTTPS**: Always use HTTPS in production
2. **API Keys**: Keep OpenClaw API key secure
3. **Rate Limiting**: Add rate limiting to prevent abuse
4. **Input Validation**: Already implemented, but monitor logs
5. **CORS**: Restrict origins in production

### Example Rate Limiting:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/summarize")
@limiter.limit("5/minute")
async def summarize_video(...):
    ...
```

## Tips & Best Practices

### For Users:
- 🎯 Use specific questions for better answers
- 🌍 Switch languages anytime during Q&A
- 💡 Try suggested questions first
- 📝 Videos with good transcripts work best

### For Developers:
- 📊 Monitor OpenClaw response times
- 🔄 Implement caching for frequently accessed videos
- 📈 Add analytics to track popular videos
- 🔐 Implement user authentication for advanced features

## Future Enhancements

Planned features for the web interface:

- [ ] User accounts and history
- [ ] Bookmark favorite summaries
- [ ] Export summaries as PDF/Markdown
- [ ] Video playlist support
- [ ] Real-time collaboration
- [ ] Chrome extension integration
- [ ] Mobile app (React Native)

## Support

Need help with the web interface?

- 📧 Email: support@eywa.ai
- 💬 GitHub Issues: [Report a bug](https://github.com/yourusername/eywa/issues)
- 📚 Documentation: [Full docs](https://docs.eywa.ai)

---

**Built with ❤️ using FastAPI, OpenClaw, and modern web technologies**
