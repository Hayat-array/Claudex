# Vercel deployment guide — Claudex

## 5.79 GB bundle failure — old preview branch (December 16, 2026)

The failed Vercel preview deployment cloned **`ci-python-compile-20261215` at `ac889c4`**, not the fixed `main` branch. Its old `requirements.txt` installs Torch, sentence-transformers, LangChain, FAISS and other ML libraries, producing a **5,789.69 MB** bundle above the 500 MB function limit.

**Do not click Redeploy on that failed preview.** That repeats the old source. Deploy the latest commit from **`main`** (or a new preview branch based on the fixed `main`). The current main installs only a lightweight Flask/requests/pymongo runtime; heavy local AI dependencies are stored in `requirements-agent.txt`.

A GitHub Action now checks for heavyweight dependencies and measures installed runtime packages against a 300 MiB budget. This is not a measurement of Vercel's entire function package and does not guarantee a successful live build.

For Production: **Settings → Git** should reference `Hayat-array/Claudex` with branch `main`. **Deployments → Create Deployment → Production** should use the latest `main` source. The old CI-only PR/preview branch is obsolete.

---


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
