# Production Deployment

Deploy TymePay to production with Vercel (frontend) and Render (backend).

**Time:** 30 minutes | **Cost:** Free tier available

---

## Prerequisites

- GitHub account
- [Render](https://render.com) account (free)
- [Vercel](https://vercel.com) account (free)
- Code pushed to GitHub

---

## Step 1: OAuth Setup

### Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → **APIs & Services** → **Credentials**
3. **Create Credentials** → **OAuth 2.0 Client ID**
4. Type: **Web application**
5. Redirect URI: `https://your-backend.onrender.com/auth/callback/google`
6. Save **Client ID** and **Client Secret**

### GitHub OAuth (Optional)

1. Go to [GitHub Settings](https://github.com/settings/developers) → **OAuth Apps**
2. **New OAuth App**
3. Callback: `https://your-backend.onrender.com/auth/callback/github`
4. Save **Client ID** and **Client Secret**

---

## Step 2: Deploy Backend (Render)

### Create Database

1. Log in to [Render](https://dashboard.render.com)
2. **New** → **PostgreSQL**
3. Name: `tymepay-db`
4. Plan: **Free**
5. **Create Database**
6. Copy **Internal Database URL**

### Create Web Service

1. **New** → **Web Service**
2. Connect GitHub repository
3. Configure:
   - **Name:** `tymepay-api`
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build:** `pip install -r requirements.txt`
   - **Start:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan:** Free

4. Add environment variables:

```bash
DATABASE_URL=<internal-database-url>
ENVIRONMENT=production
JWT_SECRET=<generate-random-32-char>
WEBHOOK_SECRET=<generate-random-32-char>
FRONTEND_URL=https://your-app.vercel.app
GOOGLE_CLIENT_ID=<from-step-1>
GOOGLE_CLIENT_SECRET=<from-step-1>
GITHUB_CLIENT_ID=<from-step-1>
GITHUB_CLIENT_SECRET=<from-step-1>
```

**Generate secrets:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

5. **Create Web Service**
6. Wait for deployment (2-3 minutes)
7. Verify: `https://your-api.onrender.com/health`

---

## Step 3: Deploy Frontend (Vercel)

1. Log in to [Vercel](https://vercel.com)
2. **Add New** → **Project**
3. Import GitHub repository
4. Configure:
   - **Framework:** Vite
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `build`

5. Add environment variable:
   ```
   VITE_API_URL=https://your-api.onrender.com
   ```

6. **Deploy**
7. Wait (2-3 minutes)
8. Copy Vercel URL

---

## Step 4: Update Configuration

### Update Backend

1. Render → Your Service → Environment
2. Update `FRONTEND_URL` to Vercel URL
3. **Save Changes** (auto-redeploys)

### Update OAuth Apps

Add production redirect URIs:
- **Google:** `https://your-api.onrender.com/auth/callback/google`
- **GitHub:** `https://your-api.onrender.com/auth/callback/github`

---

## Step 5: Verify

1. Visit Vercel URL
2. Login with Google/GitHub
3. Create a payout
4. Test payment processing

✅ **You're live!**

---

## Auto-Deployment

Every push to `main` branch:
- Auto-deploys backend to Render
- Auto-deploys frontend to Vercel

---

## Troubleshooting

### CORS Errors

**Solution:** Verify `FRONTEND_URL` matches Vercel URL (no trailing slash)

### OAuth Fails

**Solution:** Verify redirect URIs in OAuth apps match Render URL exactly

### Cold Starts (Free Tier)

**Explanation:** Render free tier sleeps after 15 minutes  
**Solution:** Upgrade to paid tier ($7/month) or accept delay

### Environment Variables Not Working

**Solution:** Wait 2-3 minutes for auto-redeploy after changes

---

## Monitoring

- **Render Logs:** Dashboard → Service → Logs
- **Vercel Logs:** Dashboard → Project → Deployments → Logs
- **Health Check:** `https://your-api.onrender.com/health`
- **API Docs:** `https://your-api.onrender.com/docs`

---

## Cost

### Free Tier
- Render Web Service: Free (sleeps after 15 min)
- Render PostgreSQL: Free (90 days)
- Vercel: Free (100GB bandwidth)
- **Total: $0/month**

### Production Tier
- Render Web Service: $7/month
- Render PostgreSQL: $7/month
- Vercel: $20/month
- **Total: $34/month**

---

[← Back to Documentation](README.md)
