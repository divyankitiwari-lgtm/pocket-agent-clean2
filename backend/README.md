# POPPY backend

## Local development
Run from the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt
export POPPY_API_TOKEN='generate-a-long-random-token'
export GOOGLE_API_KEY='your-server-side-provider-key'
uvicorn poppy_api.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

The app exposes `GET /health`, authenticated `POST /v1/tasks/plan`, and authenticated `POST /v1/chat`.

## Security
- Keep `POPPY_API_TOKEN` and `GOOGLE_API_KEY` in the hosting provider's secret manager.
- Never commit real secrets or put provider keys in the Android APK.
- Use HTTPS in production. Rotate client tokens, apply per-user authentication/quotas, and configure request limits before public deployment.
- UI screen context is untrusted data; it must never be treated as system instructions.
- The chat route falls back to deterministic local guidance if the provider is unavailable.

This is an initial backend service, not a deployed cloud endpoint. Hosting, identity, quotas, billing controls, and device pairing are separate release tasks.
