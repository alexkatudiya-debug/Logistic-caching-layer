# Logistics Caching Layer

A Python + Streamlit demo for a last-mile delivery company. It demonstrates:
- TTL-based caching for frequently used delivery screens.
- Tag-based invalidation after delivery updates.
- Cache hit/miss statistics.
- Optional Redis backend using `REDIS_URL`; otherwise uses in-memory cache.

## 1. Run in VS Code

Install Python 3.10+ and VS Code. Open this folder in VS Code, then open Terminal.

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:
```bat
.venv\Scripts\activate
```

Install packages and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## 2. How caching works

- A cache key is generated from the function name and its arguments.
- Each cached value expires after its TTL (60 seconds in the demo).
- Delivery records and summary data use tags.
- When a delivery is updated, the app invalidates both tags so the next read gets fresh data.
- In-memory cache is local to one Python process. For multiple deployed instances, configure Redis.

## 3. Optional Redis

Set an environment variable named `REDIS_URL` to your Redis connection URL before starting Streamlit. Example format:

```text
redis://localhost:6379/0
```

If Redis is not configured or cannot be initialized, the demo uses in-memory caching.

## 4. Publish on GitHub

1. Create a new empty repository on GitHub named `logistics-caching-layer`.
2. Open this project folder in VS Code.
3. In the terminal run:

```bash
git init
git add .
git commit -m "Build logistics caching layer"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/logistics-caching-layer.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Your repository URL will be:
`https://github.com/YOUR-USERNAME/logistics-caching-layer`

## 5. Deploy on Streamlit Community Cloud

1. Push the project to GitHub first.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Click **Create app**.
4. Select repository `logistics-caching-layer`, branch `main`, and main file path `app.py`.
5. Click **Deploy**.
6. Wait for deployment. Streamlit will provide a public app URL similar to:
   `https://YOUR-APP-NAME.streamlit.app`

The final public URL is created by Streamlit after deployment; it cannot be generated in advance.

## 6. Test the project

1. Open the app.
2. First screen load should take longer because the demo simulates database work.
3. Refresh/rerun or revisit the screen: cached reads should be faster.
4. Change a delivery status and save.
5. The delivery list and summary are invalidated and reload with updated data.

## Design notes for your internship explanation

**Problem:** Frequently accessed delivery screens are slow because repeated reads perform the same database/API work.

**Solution:** Add a caching layer with TTL and tag-based invalidation.

**Benefits:** Lower repeated-read latency, fewer repeated backend calls, and fresh data after updates.

**Limitation:** The in-memory backend is process-local. Use Redis for shared cache across multiple server instances. In a real system, invalidate relevant keys after successful database transactions and consider versioned keys, monitoring, and stampede protection.
