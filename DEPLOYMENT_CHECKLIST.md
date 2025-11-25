# Quick Deployment Checklist

## Pre-Deployment
- [ ] All code is committed to Git
- [ ] Repository is pushed to GitHub (make it public for submission)
- [ ] Test locally: `python main.py` or `uvicorn main:app --reload`
- [ ] Verify search works: `curl "http://localhost:8000/search?q=test"`

## Choose Your Platform

### 🚀 Google Cloud Run (Recommended - Fast & Free Tier Available)
1. [ ] Install Google Cloud SDK
2. [ ] Run: `gcloud auth login`
3. [ ] Run: `gcloud config set project YOUR_PROJECT_ID`
4. [ ] Run: `gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/message-search`
5. [ ] Run: `gcloud run deploy message-search --image gcr.io/YOUR_PROJECT_ID/message-search --platform managed --region europe-west1 --allow-unauthenticated`
6. [ ] Copy the provided URL

### 🟣 Heroku (Easy Setup)
1. [ ] Install Heroku CLI
2. [ ] Run: `heroku login`
3. [ ] Run: `heroku create your-app-name`
4. [ ] Run: `git push heroku main`
5. [ ] Run: `heroku open` to get URL

### 🚂 Railway (Simple & Modern)
1. [ ] Install Railway CLI: `npm i -g @railway/cli`
2. [ ] Run: `railway login`
3. [ ] Run: `railway init`
4. [ ] Run: `railway up`
5. [ ] Get URL from Railway dashboard

### 🎨 Render (GitHub Integration)
1. [ ] Push code to GitHub
2. [ ] Connect repository in Render dashboard
3. [ ] Deploy automatically
4. [ ] Get URL from Render dashboard

## Post-Deployment Verification
- [ ] Test root endpoint: `curl https://your-url.com/`
- [ ] Test search: `curl "https://your-url.com/search?q=ticket"`
- [ ] Check API docs: `https://your-url.com/docs`
- [ ] Verify response time < 100ms
- [ ] Test pagination: `curl "https://your-url.com/search?q=test&page=2&limit=5"`

## Share Your Work
- [ ] Update README with deployed URL
- [ ] Share GitHub repository link
- [ ] Share deployed service URL

