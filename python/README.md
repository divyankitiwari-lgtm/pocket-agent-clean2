# POPPY Python Core

Milestone 1 contains a standard-library-only orchestration foundation.

Run tests from the repository root:

```bash
PYTHONPATH=python python -m unittest discover -s python/tests -v
```

The planner is deliberately deterministic and conservative. It is a baseline for later cloud/local model adapters, not an LLM and not an execution tool. Device actions are delegated to the Android app through a future authenticated task protocol.
