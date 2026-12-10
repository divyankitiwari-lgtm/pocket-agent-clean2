# POPPY backend

## Local development

Run from the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt
export FIREBASE_PROJECT_ID='your-firebase-project-id'
export GOOGLE_API_KEY='your-server-side-provider-key'
uvicorn poppy_api.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

The service exposes `GET /health`, authenticated `POST /v1/tasks/plan`, and authenticated `POST /v1/chat`.

## Authentication and secrets

- Protected routes require a Firebase Authentication ID token in `Authorization: Bearer <id-token>`.
- The backend verifies the token signature, expiry, issuer, subject, and audience against `FIREBASE_PROJECT_ID` using Google's maintained `google-auth` library.
- Set `FIREBASE_PROJECT_ID` to the exact Firebase project ID used by the Android app. This is a project identifier, not a secret.
- Set `GOOGLE_API_KEY` only in the hosting provider's secret/environment-variable settings. Never commit it or put it in the APK.
- Do not configure or use the old `POPPY_API_TOKEN` shared-token scaffold.
- The Android client still needs a follow-up change to obtain a fresh Firebase ID token from the signed-in Firebase user and attach it to backend requests. Until that client integration is complete, the deployed API is not yet connected to the app.
- Token signature/expiry validation does not perform Firebase account-revocation checks. Add Firebase Admin verification with revocation checking if that stronger control is required for a later production release.
- Use HTTPS. Add per-user rate limits, usage quotas, request limits, and redacted logs before wider release.

## API behavior

The chat route uses Gemini when configured and returns deterministic local guidance if the provider is unavailable. The fallback is not a full local language model.

This backend is source code only until it is deployed and connected to the Android client.
