# POPPY AI

> **Status:** active development. This is the POPPY branch, not yet a finished personal assistant.

## Current implementation
- Existing Kotlin Android app, AccessibilityService, and task controls.
- Python orchestration core: task models, deterministic planner, agent routing, risk policy and task lifecycle.
- FastAPI backend source: health, authenticated planning and chat routes; Gemini provider adapter reads a server-side environment secret; local deterministic fallback.
- Android voice-to-text task capture and text-to-speech response controls.
- CI tests for the Python core and backend, plus a GitHub Actions debug APK workflow.
- Android app label and dashboard branding updated to POPPY.

## Still outstanding
The backend is not deployed or connected to the Android client. The app still has legacy API-key entry and direct-provider code. Production identity, per-user quotas, local LLM inference, wake-word mode, phone calls, SMS, alarms, developer/research tools, and full end-to-end device automation are not yet complete. Do not treat the current build as a production assistant.

## Product decisions
- Cloud AI with local fallback.
- Voice and text; optional wake-word must be opt-in.
- Autonomous low-risk actions; confirmation for sensitive actions.
- Provider secrets belong on the backend, never in the APK.
- Android 10 target; no root or Shizuku.

## Development branch
Use `feature/poppy-unified-core`. The original `main` branch is preserved.

## Run tests
From the repository root:

```bash
pip install -r backend/requirements.txt
PYTHONPATH=python:backend python -m unittest discover -s python/tests -v
PYTHONPATH=python:backend python -m unittest discover -s backend/tests -v
```

## Build APK
Open **Actions** and select **POPPY Android Build** on `feature/poppy-unified-core`. A successful run uploads `poppy-debug-apk`.

## Documentation
See [POPPY_ARCHITECTURE.md](POPPY_ARCHITECTURE.md) and [backend/README.md](backend/README.md).

## Platform and safety boundaries
Android permissions, AccessibilityService access, default dialer/SMS roles, alarms, notifications and background execution are controlled by Android and the user. POPPY must not bypass these protections. Sending messages, calls, purchases, deleting data, account/security changes and sharing sensitive content require confirmation or a platform-mediated user action.
