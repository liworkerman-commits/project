# Changes from audit (auto-applied)
Date: 2025-11-11T08:28:23.867945

- Implemented provider abstraction and fixed Gemini endpoint/payload.
- Added fallback chain with retries and header masking.
- Strengthened file sandbox and reminders storage.
- Added CLI entry point and minimal conversation history model.
- Added smoke test for fallback logic.
- Added CI workflow with lint/audit placeholders.
- Updated/created `.env.example` with all necessary variables.
## 2025-11-11 Patch
- Protect API keys in logs: mask keys in URLs and headers.
- Gemini: moved API key from query string to `x-goog-api-key` header.
- Ensure redaction filter installs at startup (`utils.logging.install_redaction_filter()`).
- Added simple RateLimiter utility (not yet wired by default).
- Expanded `.gitignore` to cover virtualenv, caches and build artifacts.
- No files deleted (legacy_23232-main kept intact).
