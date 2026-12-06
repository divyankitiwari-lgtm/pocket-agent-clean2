# POPPY AI

> **Status:** Milestone 1 foundation in active development. This branch combines the existing Pocket Agent Android prototype with the POPPY multi-agent orchestration architecture. It is not yet a finished personal assistant.

## Product decisions
- Cloud AI backend with local AI fallback.
- Voice and text interface; optional wake-word mode must be opt-in.
- Autonomous execution for low-risk tasks; explicit confirmation for sensitive actions.
- Provider API keys must remain on a private backend, never in the distributed APK.
- Android 10 compatibility target; no root or Shizuku dependency.

## Current implementation
- Existing Android client remains Kotlin with an AccessibilityService and task controls.
- POPPY Python core includes task models, deterministic intent routing, a conservative planner, sensitive-action confirmation policy, and task lifecycle management.
- Kotlin POPPY task protocol models define the Android/backend boundary.
- GitHub Actions runs Python unit tests and builds a debug Android APK on this feature branch.
- The existing app still contains legacy provider-key setup paths. The secure backend migration and removal of user-facing key entry are **not yet implemented**.
- The new planner is a deterministic baseline, not a trained LLM and not yet connected to real device tools.

## Development branch
Use `feature/poppy-unified-core` for POPPY work. The original `main` branch is preserved and is not modified by this milestone.

## Run Python core tests
From the repository root:

```bash
PYTHONPATH=python python -m unittest discover -s python/tests -v
```

## Build Android APK
Open **Actions** and select **POPPY Android Build** on the `feature/poppy-unified-core` branch. A successful run uploads the `poppy-debug-apk` artifact.

## Architecture
See [POPPY_ARCHITECTURE.md](POPPY_ARCHITECTURE.md) for component boundaries, provider-key handling, Android permissions, and milestones.

## Security and platform boundaries
- Do not hardcode provider secrets in Android, Python, C++, Java, C#, or source control. Use backend secret storage and per-user quotas.
- Android owns runtime permissions, AccessibilityService, telephony/default-dialer roles, SMS/default-messaging roles, notifications, alarms, and device-local actions.
- POPPY must not bypass Android permission prompts, default-app roles, lock screens, or application security boundaries.
- Sending messages, calls, purchases, deleting data, account/security changes, and sharing sensitive content require explicit user confirmation or platform-mediated user action.
- Accessibility coverage varies by app and screen; no universal control guarantee is possible.
- Voice, wake-word listening, telephony, messaging, cloud authentication, local model inference, and production memory are future milestones and are not claimed as complete.

## Legacy Firebase notes
The Android project still contains Firebase client dependencies and starter security rules from the Pocket Agent prototype. Firebase configuration is not included in the repository. Firebase is not a requirement for the new POPPY orchestration core; any future account service must be configured and security-tested before production use.
