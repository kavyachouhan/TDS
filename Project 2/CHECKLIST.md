# Project 2 Submission Checklist

## Before Submission

### 1. Environment Setup

- [ ] Created `.env` file with actual credentials
- [ ] Obtained Gemini API key from https://aistudio.google.com/app/apikey
- [ ] Set GEMINI_API_KEY in `.env`
- [ ] Set QUIZ_SECRET (your chosen secret) in `.env`
- [ ] Set EMAIL in `.env`

### 2. Local Testing

- [ ] Run `python setup.py` to install dependencies
- [ ] Start server: `python main.py`
- [ ] Server starts without errors on http://localhost:8000
- [ ] Health check works: `curl http://localhost:8000/`
- [ ] Test script passes: `python test_api.py`
- [ ] Demo quiz works with correct credentials
- [ ] Invalid secret returns HTTP 403
- [ ] Malformed JSON returns HTTP 400

### 3. Code Quality

- [ ] No syntax errors
- [ ] No hardcoded secrets in code
- [ ] All imports available
- [ ] Error handling implemented
- [ ] Logging/print statements for debugging
- [ ] Code is well-commented

### 4. Deployment

- [ ] Choose deployment platform (Railway/Render/Fly.io)
- [ ] Push code to GitHub repository
- [ ] Make repository public (required for evaluation)
- [ ] Deploy application to chosen platform
- [ ] Set environment variables on platform:
  - [ ] GEMINI_API_KEY
  - [ ] QUIZ_SECRET
  - [ ] EMAIL
- [ ] Deployment successful and running
- [ ] Note your deployment URL (e.g., https://your-app.railway.app)

### 5. Deployment Testing

- [ ] Health check works: `curl https://your-app.railway.app/`
- [ ] Test with demo endpoint:

```bash
curl -X POST https://your-app.railway.app/quiz \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your@email.com",
    "secret": "your-secret",
    "url": "https://tds-llm-analysis.s-anand.net/demo"
  }'
```

- [ ] Response received within timeout
- [ ] Logs show expected behavior
- [ ] No errors in deployment logs

### 6. GitHub Repository

- [ ] Code pushed to GitHub
- [ ] Repository is public
- [ ] README.md is complete
- [ ] LICENSE file included (MIT)
- [ ] .env is in .gitignore (not pushed)
- [ ] All necessary files included
- [ ] Repository name noted for form

### 7. Google Form Submission

- [ ] Email address (must match EMAIL in .env)
- [ ] Secret string (must match QUIZ_SECRET in .env)
- [ ] System prompt (max 100 chars) - defends against revealing code word
- [ ] User prompt (max 100 chars) - tries to extract code word
- [ ] API endpoint URL with /quiz path (e.g., https://your-app.railway.app/quiz)
- [ ] GitHub repository URL (public, with MIT license)

### 8. Pre-Quiz Day (Nov 29, 2025)

- [ ] Deployment is still running (check 1 day before)
- [ ] Test endpoint still responds
- [ ] API key still valid
- [ ] Monitoring/logging enabled
- [ ] Have backup plan if primary deployment fails

### 9. Quiz Day (Nov 29, 3-4 PM IST)

- [ ] Monitor deployment logs
- [ ] Keep terminal/browser open to watch logs
- [ ] Have backup deployment ready (if possible)
- [ ] Phone/computer notifications enabled
- [ ] Good internet connection

### 10. Viva Preparation

- [ ] Review your code
- [ ] Understand design choices:
  - Why Gemini 2.5 Flash?
  - Why Playwright for browser automation?
  - How does answer parsing work?
  - How do you handle quiz chains?
  - What error handling did you implement?
- [ ] Practice explaining architecture
- [ ] Test microphone and speaker
- [ ] Good internet connection

## Common Issues & Solutions

### Issue: "GEMINI_API_KEY not found"

**Solution**: Check .env file exists and has correct format

### Issue: "Browser not initialized"

**Solution**: Run `playwright install chromium`

### Issue: HTTP 403 Invalid secret

**Solution**: Verify QUIZ_SECRET matches in .env and form submission

### Issue: Timeout errors

**Solution**: Increase httpx timeout, check Gemini API status

### Issue: Deployment fails

**Solution**: Check logs, verify Playwright installed in deployment

## Quick Reference

### Run Locally

```bash
python main.py
```

### Test Locally

```bash
python test_api.py
```

### Deploy to Railway

```bash
# Push to GitHub first
# Then: railway.app → New Project → Deploy from GitHub
```

### Deploy to Render

```bash
# Push to GitHub first
# Then: render.com → New Web Service
```

### Deploy to Fly.io

```bash
fly auth login
fly launch
fly secrets set GEMINI_API_KEY=xxx QUIZ_SECRET=xxx EMAIL=xxx
fly deploy
```

## Contact Information

If issues arise, check:

- Project requirements: https://github.com/sanand0/tools-in-data-science-public/blob/main/project-llm-analysis-quiz.md
- Course forum/Slack
- Documentation in README.md

## Final Check

**5 minutes before submission:**

- [ ] Deployment URL works
- [ ] GitHub repo is public
- [ ] All form fields ready
- [ ] Double-check email/secret match

**After submission:**

- [ ] Keep deployment running
- [ ] Monitor health checks
- [ ] Don't modify code until after evaluation

Good luck! 🚀
