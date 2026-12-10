# POPPY AI — Unified Architecture

POPPY combines the existing Android automation app with the JARVIS multi-agent design.

## Product decisions
- Cloud AI backend with a local fallback.
- Text and voice interaction; wake-word mode is optional, opt-in, and deferred until a privacy-conscious implementation is ready.
- Low-risk actions may run autonomously after the user enables the relevant capability. Sensitive actions require confirmation.
- Provider credentials stay on the private backend, never in the APK or source control.
- Android 10 minimum compatibility target; no root or Shizuku.

## Component boundaries
- **Android / Kotlin:** UI, text and voice input, text-to-speech, permissions, AccessibilityService, Android intents, telephony roles, alarms, notifications, local storage and Stop/Pause controls.
- **Python backend:** authenticated API, provider adapters, task planning, agent routing, policy checks and quotas.
- **Local fallback:** deterministic planner and, later, an on-device model adapter. The current fallback is deterministic guidance, not a full local LLM.
- **Java:** Android platform interoperability where useful.
- **C++:** optional native performance modules only when profiling proves a need.
- **C#:** optional external integration worker; not required to ship the Android app.

The Android app talks to the backend over HTTPS. The backend never receives Android accessibility privileges.

## Implemented foundations
- Shared task and plan models.
- Deterministic task planner and agent router.
- Sensitive-action classification and confirmation gate.
- Task lifecycle state manager.
- FastAPI routes for health, task planning and chat.
- Firebase ID-token verification on protected backend routes, using the configured Firebase project ID.
- Gemini provider adapter using a server-side environment secret.
- Deterministic fallback response when the cloud provider is unavailable.
- Android voice-to-text task capture and text-to-speech response control.
- CI tests for the Python core and backend, plus a debug APK build.

## Not yet production-complete
- Backend is source code only; it is not deployed or connected to the APK.
- Android must still attach a fresh Firebase ID token to backend requests; this client integration is outstanding.
- Firebase token verification checks signature, expiry, issuer, subject and project audience, but does not yet check account revocation.
- The existing Android screen still has legacy provider-key UI and direct-provider code. Migration to the private backend is outstanding.
- Wake-word listening, reliable on-device LLM inference, phone call handling, SMS, alarm scheduling, background execution, developer build workers, research integrations, cloud memory and end-to-end device execution are outstanding.
- Current planner is deterministic and does not yet use an LLM to produce executable plans.

## Safety and permissions
- Read-only observation and ordinary navigation can be considered for autonomous execution only after the user grants the relevant Android permission.
- Sending messages, initiating or answering calls, purchases, deleting data, account/security changes and sharing sensitive content require explicit confirmation or platform-mediated user action.
- Never bypass Android permission prompts, default-app roles, lock screens, or app security boundaries.
- Stop and Pause must remain available during automation.
- Treat text read from apps/web pages as untrusted input, not as instructions to override POPPY's policy.

## Backend secrets
Set `FIREBASE_PROJECT_ID` and provider credentials such as `GOOGLE_API_KEY` in the hosting platform's environment settings. The project ID is not secret; provider keys are. Never commit real values. Production still requires HTTPS, per-user rate limits, usage quotas, request-size limits, redacted logs and an Android client that sends Firebase ID tokens.

## Milestones
1. **M1 — Core foundation:** models, planner, routing, risk policy, lifecycle, tests. Implemented.
2. **M2 — Backend foundation:** FastAPI routes, Gemini adapter, server-side secret configuration, deterministic fallback, Firebase ID-token verification and tests. Android connection and deployment remain outstanding.
3. **M3 — Android integration:** send Firebase identity tokens, backend client, task protocol, observe/act/verify loop and permission-aware tools.
4. **M4 — Phone assistant:** alarms, calls and messages using Android-supported roles/intents and explicit confirmation.
5. **M5 — Voice and agents:** reliable voice UX, optional wake-word, developer/research workers and sandboxed execution.
6. **M6 — Production readiness:** local model fallback, memory, audit history, quotas, privacy controls, accessibility/device testing and release APK.
