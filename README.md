# 🔋 AGM Battery Test Analytics — Proper Web App

A full-stack web application replacing the old Streamlit version.
Built with **FastAPI** (backend) + **HTML/CSS/JS** (frontend).
Password-protected. Deploy in minutes on Railway or Render (both free).

---

## Project Structure

```
battery_app/
├── backend/
│   ├── main.py           ← FastAPI app (API + serves frontend)
│   └── requirements.txt
├── frontend/
│   └── index.html        ← Full dashboard (single file)
├── requirements.txt      ← Root-level (for deployment platforms)
├── Procfile              ← For Railway / Heroku
├── railway.json          ← Railway config
├── render.yaml           ← Render config
└── .gitignore
```

---

## ⚡ Quick Start — Run Locally

### 1. Install Python dependencies
```bash
cd battery_app
pip install -r requirements.txt
```

### 2. Set your password (optional — default is `battery2024`)
```bash
# Windows
set APP_PASSWORD=YourSecretPassword

# Mac/Linux
export APP_PASSWORD=YourSecretPassword
```

### 3. Run the server
```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. Open browser
```
http://localhost:8000
```

---

## 🚀 Deploy to Railway (Recommended — Free)

### Step 1 — Push to GitHub
```bash
cd battery_app
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/battery-app.git
git push -u origin main
```

### Step 2 — Create Railway project
1. Go to **https://railway.app** → Sign up / Log in (free)
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select your repository
4. Railway auto-detects Python and deploys ✅

### Step 3 — Set your password
1. In Railway dashboard → click your service → **"Variables"** tab
2. Add variable:
   - Key: `APP_PASSWORD`
   - Value: `YourSecretPassword` (choose something strong!)
3. Railway redeploys automatically

### Step 4 — Get your URL
- Railway gives you a URL like: `https://battery-app-production.up.railway.app`
- Share this with your team — they'll see the login screen

---

## 🚀 Deploy to Render (Alternative — Also Free)

### Step 1 — Push to GitHub (same as above)

### Step 2 — Create Render Web Service
1. Go to **https://render.com** → Sign up / Log in
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repo
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Environment:** Python 3

### Step 3 — Set environment variable
- Under **"Environment"** → Add `APP_PASSWORD` = `YourSecretPassword`

### Step 4 — Deploy
- Click **"Create Web Service"** — done!

---

## 🔐 Changing the Password

**Locally:** set environment variable `APP_PASSWORD` before running.

**On Railway/Render:** update the `APP_PASSWORD` variable in the dashboard.
The app redeploys automatically. All existing sessions are invalidated.

---

## 📋 Features

| Feature | Details |
|---|---|
| 🔐 Password login | Session-based, token auth |
| 📂 File upload | Excel (.xlsx) and CSV — multiple files |
| 📊 Summary metrics | Total records, unique batteries, failures, failure % |
| 📈 Charts | Daily tested vs failed, SAP code analysis, failure reasons |
| 🔁 Duplicates tab | Batteries tested more than once |
| ❌ Failed batteries | Full list with all test values |
| ⬇ CSV export | Download duplicates or failed batteries |
| 🎛 SAP filters | Toggle SAP codes on/off to filter all charts |

---

## 🛠 Troubleshooting

**"Module not found" error on deploy:**
Make sure `requirements.txt` is in the root of the repo (not just in `backend/`).

**App works locally but not on Railway:**
Check that `APP_PASSWORD` env variable is set in the Railway Variables tab.

**Charts not loading:**
The app needs internet access to load Chart.js from CDN. If on a private network, download Chart.js and host it locally.

**Upload fails:**
Files must have columns: `SAPCode`, `BSerialNo`, `TestDate`, `TestTime`, `TestResult`.
