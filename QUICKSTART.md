# 🚀 EYWA Quick Start Guide

Get up and running with EYWA in less than 5 minutes!

## Prerequisites Checklist

Before starting, make sure you have:

- [ ] Python 3.11 or higher installed
- [ ] OpenClaw LLM running (local) OR OpenClaw API access
- [ ] Telegram Bot Token (only if using Telegram bot)

## Step-by-Step Setup

### 1. Install Dependencies

**Windows:**
```cmd
setup_windows.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

Or manually:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:

**Windows:**
```cmd
copy .env.example .env
```

**Linux/Mac:**
```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# For Web Interface ONLY (minimum required):
OPENCLAW_BASE_URL=http://localhost:11434/api/generate
MODEL_NAME=openclaw

# For Telegram Bot (also required):
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
```

### 3. Start OpenClaw (if using local)

```bash
# Example for Ollama-based OpenClaw
ollama serve

# In another terminal
ollama pull llama2  # or your preferred model
```

### 4. Run EYWA

```bash
python main.py
```

You'll see:

```
Choose mode:
1. Telegram Bot only
2. Web Interface only
3. Both (Telegram Bot + Web Interface)

Enter mode (1/2/3) [default: 3]:
```

## For Web Interface (Recommended First!)

**Choose Option 2**

```
Enter mode (1/2/3) [default: 3]: 2
```

Then open your browser:

```
http://localhost:8000
```

### Try It Out:

1. **Paste a YouTube URL** (try a short video first)
   ```
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   ```

2. **Select Language**: English (default)

3. **Click "Generate Summary"**

4. **Wait 10-30 seconds** for processing

5. **View the summary** with key points

6. **Ask questions** about the video!

## For Telegram Bot

**Choose Option 1 or 3**

### Get Telegram Bot Token:

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow instructions to create your bot
4. Copy the token and add to `.env`:
   ```env
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

### Use the Bot:

1. Find your bot on Telegram
2. Send `/start`
3. Send a YouTube link
4. Get instant summary
5. Ask questions!

## Troubleshooting

### "OpenClaw connection failed"

**Check if OpenClaw is running:**
```bash
curl http://localhost:11434/api/generate
```

**Start OpenClaw:**
```bash
# For Ollama
ollama serve
```

### "Port 8000 already in use"

**Change the port in `.env`:**
```env
WEB_PORT=8080
```

**Or kill the process:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### "Module not found" error

**Reinstall dependencies:**
```bash
pip install -r requirements.txt --force-reinstall
```

### "Transcript not available"

- Make sure the video has captions/subtitles enabled
- Try a different video
- Check if the video is public

## Testing Your Setup

### Test 1: Health Check

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{"status": "healthy", "service": "EYWA"}
```

### Test 2: Quick Summary

Use this short video for testing:
```
https://www.youtube.com/watch?v=jNQXAC9IVRw
```

Should complete in ~15 seconds.

## What's Next?

### Explore Features:

- 🌍 Try different languages (Hindi, Telugu, Tamil, Kannada)
- 💬 Ask specific questions about video content
- 📱 Use both web and Telegram interfaces
- 🔄 Process longer videos

### Read Documentation:

- 📖 [Full README](README.md) - Complete documentation
- 🌐 [Web Interface Guide](WEB_INTERFACE.md) - Web-specific features
- 🏗️ [Architecture Overview](README.md#architecture) - System design

### Customize:

- 🎨 Change colors in `app/web/static/css/style.css`
- ⚙️ Adjust LLM parameters in `.env`
- 🔧 Add custom features to handlers

## Common Use Cases

### Students

```
Use Case: Summarize lecture videos
Benefits: Quick revision, key concepts extraction, Q&A for clarification
```

### Professionals

```
Use Case: Process conference talks and webinars
Benefits: Save time, extract actionable insights, searchable summaries
```

### Content Creators

```
Use Case: Research competitor content, analyze trends
Benefits: Fast content analysis, topic extraction, audience insights
```

### Researchers

```
Use Case: Process tutorial videos, extract methodology
Benefits: Quick literature review, technical detail extraction
```

## Configuration Examples

### For Short Videos (< 10 minutes):

```env
MAX_TOKENS=1024
TEMPERATURE=0.7
```

### For Long Videos (> 30 minutes):

```env
MAX_TOKENS=2048
TEMPERATURE=0.6
```

### For Technical Content:

```env
TEMPERATURE=0.5  # Lower for more factual responses
```

### For Creative Content:

```env
TEMPERATURE=0.8  # Higher for more varied responses
```

## Performance Tips

1. **Start with short videos** (< 10 min) for testing
2. **Use generated transcripts** work better than auto-translated
3. **Clear, specific questions** get better answers
4. **One video at a time** for optimal performance
5. **Monitor OpenClaw memory** usage for long sessions

## Getting Help

### Check Logs:

```bash
tail -f eywa_bot.log
```

### Enable Debug Mode:

Edit `.env`:
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

### Report Issues:

- GitHub Issues: [Report Bug](https://github.com/yourusername/eywa/issues)
- Include: Error message, video URL (if applicable), logs
- Provide: Python version, OS, OpenClaw version

## Success Indicators

You know everything is working when:

✅ Web interface loads at http://localhost:8000  
✅ Health check returns `{"status": "healthy"}`  
✅ Test video processes in < 30 seconds  
✅ Summaries have 5 key points  
✅ Q&A returns relevant answers  
✅ No errors in `eywa_bot.log`  

## Next Steps

Now that EYWA is running:

1. **Bookmark your instance** at `http://localhost:8000`
2. **Add your bot to Telegram** for mobile access
3. **Try different video types** and languages
4. **Share summaries** with friends/colleagues
5. **Customize** the experience to your needs

---

**🎉 Congratulations! You're now ready to use EYWA!**

Have questions? Check the [full documentation](README.md) or [open an issue](https://github.com/yourusername/eywa/issues).

**Happy Summarizing! 🚀**
