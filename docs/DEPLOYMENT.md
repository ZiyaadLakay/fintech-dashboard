# 🚀 Production Deployment Guide

Deploy TymePay to production with **Vercel** (frontend) and **Render** (backend + database).

**Time:** 30-40 minutes | **Cost:** Free tier available

---

## Prerequisites

- GitHub account
- [Render](https://render.com) account (free)
- [Vercel](https://vercel.com) account (free)
- Code pushed to GitHub

---

## Step 1: Set Up OAuth

### Google OAuth (Recommended)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Navigate to **APIs & Services** > **Credentials**
4. Click **Create Credentials** > **OAuth 2.0 Client ID**
5. Application type: **Web application**
6. Add redirect URI: `https://your-backend-url.onrender.com/auth/callback/google`
7. Save **Client ID** and **Client Secret**

### GitHub OAuth (Optional)

1. Go to [GitHub Settings](https://github.com/settings/developers) > **OAuth Apps**
2. Click **New OAuth App**
3. Callback URL: `https://your-backend-url.onrender.com/auth/callback/github`
4. Save **Client ID** and **Client Secret**

---

## Step 2: Deploy Backend to Render

### Create Database

1. Log in to [Render](https://dashboard.render.com)
2. Click **New** > **PostgreSQL**
3. Name: `tymepay-db`
4. Plan: **Free**
5. Click **Create Database**
6. Copy the **Internal Database URL**

### Create Web Service

1. Click **New** > **Web Service**
2. Connect your GitHub repository
3. Configure:
   - **Name**: `tymepay-api`
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

4. Add environment variables:

```bash
DATABASE_URL=<paste-internal-database-url>
ENVIRONMENT=production
JWT_SECRET=<generate-random-32-char-string>
WEBHOOK_SECRET=<generate-random-32-char-string>
FRONTEND_URL=https://your-app.vercel.app  # Update after Vercel
BACKEND_URL=<auto-filled-by-render>
GOOGLE_CLIENT_ID=<from-step-1>
GOOGLE_CLIENT_SECRET=<from-step-1>
GITHUB_CLIENT_ID=<from-step-1>
GITHUB_CLIENT_SECRET=<from-step-1>
BACKEND_HOST=0.0.0.0
```

**Generate secrets:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

5. Click **Create Web Service**
6. Wait for deployment (2-3 minutes)
7. Open the Shell tab and run: `python seed.py`

### Verify Backend

Visit: `https://your-api.onrender.com/health`

Should return: `{"status": "healthy", "environment": "production"}`

---

## Step 3: Deploy Frontend to Vercel

1. Log in to [Vercel](https://vercel.com)
2. Click **Add New** > **Project**
3. Import your GitHub repository
4. Configure:
   - **Framework Preset**: Vite
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `build`

5. Add environment variable:
   ```
   VITE_API_URL=https://your-api.onrender.com
   ```

6. Click **Deploy**
7. Wait for deployment (2-3 minutes)
8. Copy your Vercel URL

---

## Step 4: Update Configuration

### Update Backend

1. Go back to Render > Your Web Service > Environment
2. Update `FRONTEND_URL` to your Vercel URL
3. Click **Save Changes** (auto-redeploys)

### Update OAuth Apps

**Google:**
1. Add production redirect URI: `https://your-api.onrender.com/auth/callback/google`

**GitHub:**
1. Add production callback URL: `https://your-api.onrender.com/auth/callback/github`

---

## Step 5: Test

1. Visit your Vercel URL
2. Click **Login with Google** (or GitHub)
3. Authorize the app
4. Should redirect to dashboard
5. Test creating a payout
6. Test processing a payment

✅ **You're live!**

---

## Configuration Files Included

- `backend/render.yaml` - Optional blueprint for one-click deployment
- `frontend/vercel.json` - Vercel configuration for SPA routing
- `.github/workflows/deploy.yml` - CI/CD pipeline for automated testing

---

## Auto-Deployment

Once set up, any push to `main` branch will:
- Trigger GitHub Actions tests
- Auto-deploy backend to Render
- Auto-deploy frontend to Vercel

---

## Troubleshooting

### CORS Errors
**Problem:** `Access-Control-Allow-Origin` error  
**Solution:** Verify `FRONTEND_URL` matches Vercel URL exactly (no trailing slash)

### OAuth Fails
**Problem:** OAuth redirect shows error  
**Solution:** Verify redirect URIs in OAuth apps match your Render URL exactly

### Cold Starts (Free Tier)
**Problem:** First request takes 30+ seconds  
**Explanation:** Render free tier sleeps after 15 minutes of inactivity  
**Solution:** Upgrade to paid tier ($7/month) or accept the delay

### Environment Variables Not Working
**Solution:** After adding/changing variables, Render auto-redeploys. Wait 2-3 minutes.

---

## Monitoring

- **Render Logs**: Dashboard > Your Service > Logs
- **Vercel Logs**: Dashboard > Your Project > Deployments > Logs
- **Health Check**: `https://your-api.onrender.com/health`
- **API Docs**: `https://your-api.onrender.com/docs`

---

## Cost

### Free Tier
- Render Web Service: Free (sleeps after 15 min)
- Render PostgreSQL: Free (90 days)
- Vercel: Free (100GB bandwidth)
- **Total: $0/month**

### Production Tier
- Render Web Service: $7/month (always on)
- Render PostgreSQL: $7/month
- Vercel: $20/month (1TB bandwidth, analytics)
- **Total: $34/month**

---

## Need Help?

- Check the troubleshooting section above
- View [Render Docs](https://render.com/docs)
- View [Vercel Docs](https://vercel.com/docs)

---

**🎉 That's it! Your app is now in production.**
