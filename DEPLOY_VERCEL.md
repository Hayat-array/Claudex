# Vercel deployment guide — Claudex

The previous URL `https://claudex-six.vercel.app` showed **404 DEPLOYMENT_NOT_FOUND**. This is a Vercel platform error (missing deployment/alias), not a Flask route 404. New GitHub code alone cannot attach a missing domain.

## Re-deploy on Vercel

1. In Vercel **Settings → Git**, confirm repository `Hayat-array/Claudex`, production branch `main`, root `./`.
2. Ensure Framework Preset is **Other**, and do not override the repository `vercel.json`.
3. In **Settings → Domains**, confirm `claudex-six.vercel.app` is assigned to the project; if Vercel issued a different valid domain, use the new one.
4. Add **GROQ_API_KEY** for direct Groq chat and **SECRET_KEY** (a long random secret) for stable sessions. Add **MONGODB_URI** only if account login/signup is desired. Never share keys in screenshots/chat.
5. After deployment quota resets, deploy the latest `main` commit and check **Deployments → Ready**.
6. Open the Ready deployment's assigned domain, test `/`, `/css/style.css`, `/api/health`, and a message in chat. For errors, inspect **Runtime Logs**.

## What works in serverless mode

Vercel installs only `requirements.txt`, the slim Flask runtime. The web UI, static files, health endpoint, and **direct Groq chat** are supported. Direct chat requires `GROQ_API_KEY`.

The full LangGraph multi-tool agent and FAISS/sentence-transformer RAG are for **local or a persistent backend** only; install with `pip install -r requirements-agent.txt`. Document upload and reset of local RAG return HTTP 503 in Vercel, rather than pretending to work. Account signup/login requires `MONGODB_URI` to avoid misleading ephemeral SQLite registration.

Vercel code is read-only; transient files go to `/tmp` and are **not durable between deployments or instances**. Use persistent storage for uploaded knowledge and a separate worker for heavy local AI functionality.

If the platform shows `DEPLOYMENT_NOT_FOUND` after redeploy, fix the Vercel domain/deployment assignment; do not diagnose it as a Flask 404.
