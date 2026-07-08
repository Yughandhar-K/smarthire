# SmartHire — Free Deployment Guide (Render.com)

## Why Render?
- 100% free tier for web apps and PostgreSQL
- Auto-deploys from GitHub
- No credit card needed
- Perfect for Flask + PostgreSQL

---

## Step 1 — Prepare Your Project Locally

Make sure your project folder looks like this:

```
smarthire/
├── app.py
├── requirements.txt
├── render.yaml
├── .env.example
├── .gitignore
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── recruiter_dashboard.html
│   ├── my_applications.html
│   ├── analytics.html
│   ├── recruiter_analytics.html
│   └── apply.html
└── static/
    ├── main.css
    ├── dashboard.css
    ├── login.css
    ├── apply.css
    ├── additions.css
    └── images/
        └── logo.png
```

---

## Step 2 — Create a GitHub Repository

1. Go to https://github.com and sign in (or create a free account)
2. Click **New Repository**
3. Name it `smarthire` — set it to **Public**
4. Click **Create Repository**

Then in your project folder, open a terminal and run:

```bash
git init
git add .
git commit -m "Initial SmartHire project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/smarthire.git
git push -u origin main
```

> ⚠️ Make sure `.env` is in `.gitignore` — NEVER push your real passwords to GitHub

---

## Step 3 — Deploy on Render

1. Go to https://render.com and sign up (free, use GitHub login)
2. Click **New +** → **Web Service**
3. Connect your GitHub account and select your `smarthire` repo
4. Fill in these settings:

| Field | Value |
|---|---|
| Name | smarthire |
| Environment | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |
| Instance Type | Free |

5. Click **Advanced** → **Add Environment Variable**:
   - Key: `SECRET_KEY` → Value: any long random string (e.g. `smarthire_2026_secret_xyz`)

6. Click **Create Web Service**

---

## Step 4 — Add Free PostgreSQL Database

1. In Render dashboard → Click **New +** → **PostgreSQL**
2. Name it `smarthire-db`
3. Select **Free** tier
4. Click **Create Database**
5. Once created, copy the **Internal Database URL**
6. Go to your Web Service → **Environment** tab
7. Add environment variable:
   - Key: `DATABASE_URL`
   - Value: paste the Internal Database URL

8. Click **Save Changes** — Render will automatically redeploy

---

## Step 5 — Verify Deployment

1. Wait 2-3 minutes for the build to complete
2. Click the URL Render gives you (e.g. `https://smarthire.onrender.com`)
3. Your SmartHire app is live! 🎉

---

## Troubleshooting

**Build fails?**
- Check that `requirements.txt` is in the root folder
- Check the build logs in Render dashboard

**Database errors?**
- Make sure `DATABASE_URL` environment variable is set correctly
- The app auto-creates tables on first run via `db.create_all()`

**App loads but login fails?**
- Make sure `SECRET_KEY` is set in environment variables

---

## Local Development (MySQL or SQLite)

To run locally:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your local DB details (or leave blank for SQLite)

# Run the app
python app.py
```

Visit: http://localhost:5000

---

## Default SQLite (Easiest Local Setup)

If you leave `DATABASE_URL` blank in `.env`, the app automatically uses SQLite.
No MySQL setup needed locally!

```
# .env file — leave DATABASE_URL commented out for SQLite
SECRET_KEY=any_local_secret_key
```

---

