# POPPY AI — Unified Architecture (Milestone 1)

POPPY combines the Pocket Agent Android automation prototype with the JARVIS multi-agent concept.

## Product decisions
- Cloud AI backend with local AI fallback.
- Voice and text interaction; wake-word support is optional and opt-in.
- Autonomous execution for low-risk tasks; explicit confirmation for sensitive actions.
- No provider API keys in the Android APK, Python package, native libraries, or source control. Provider credentials belong in a private backend secret manager.
- Android 10 is the minimum compatibility target for the current tablet project. No root or Shizuku dependency.

## Runtime boundaries
- Android/Kotlin owns UI, Android permissions, AccessibilityService, telephony roles/intents, notifications, alarms, and device-local storage.
- Python owns task planning, agent routing, policy evaluation, orchestration, and provider adapters in the cloud backend. A later on-device Python runtime is optional, not required for the first APK.
- C++ is reserved for measured native performance needs; Java is used where Android/Java interoperability is useful; C# is an optional external integration worker. These are not mandatory runtime dependencies.
- The Android app communicates with the backend through a versioned HTTPS API. The backend never receives Android accessibility privileges.

## Milestone 1 scope
1. Shared task and plan models.
2. Deterministic planner baseline.
3. Agent router.
4. Risk/approval policy.
5. Task lifecycle manager.
6. Unit tests and CI workflow.

This milestone is a working orchestration foundation, not a trained foundation model and not yet a production cloud service.

## Safety and permissions
- Read-only observation and ordinary navigation may be eligible for autonomous execution when the user has enabled the relevant Android permission.
- Sending messages, initiating calls, answering calls where supported, purchases, deleting data, account/security changes, and sharing sensitive content require explicit confirmation or a platform-mediated user action.
- POPPY must not bypass Android permission prompts, default-app roles, lock screens, or app security boundaries.
- Stop and pause controls must remain available during device automation.

## Provider key handling
The Android client authenticates to POPPY's backend. The backend stores provider credentials in environment-backed secrets or a managed secret store, applies per-user quotas, and redacts credentials from logs. Never commit real API keys. Local fallback must clearly identify when it is running without cloud connectivity.

## Next milestones
- M2: authenticated backend API, provider router, quotas, local fallback adapter.
- M3: Android task protocol integration and accessibility observe/act/verify loop.
- M4: voice, alarms, telephony and messaging integrations with Android role/permission flows.
- M5: developer/research agents and sandboxed build workers.
- M6: persistent memory, audit log, and unified POPPY UI.
