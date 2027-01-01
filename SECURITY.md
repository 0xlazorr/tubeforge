# Security & Privacy Policy

TubeForge is designed to run **local-first**, protect creator privacy, and enforce strict security boundaries across both the Next.js studio dashboard and the Python media pipeline.

---

## 1. Privacy & Zero-PII Guarantees

- **No Personal Data in Repository:** Never commit real names, personal email addresses, local filesystem paths (`/Users/...`, `/home/...`), private channel IDs, OAuth tokens, or unreleased private scripts into version control.
- **Automated Privacy & Secret Leak Guard:** TubeForge includes a built-in privacy scanner (`tubeforge.rules.audit_text_privacy` and `tubeforge audit <job_id>`) that blocks live YouTube uploads if email addresses, local home directory paths, API keys, or private key material are detected in titles, descriptions, tags, captions, or scene beats.
- **Automated CI Privacy Check:** GitHub Actions runs a repository-wide privacy and secret scan on every push and pull request to catch accidental leaks before they ship.

---

## 2. Credential & Secret Management

- Store all API keys (`GEMINI_API_KEY`, `PEXELS_API_KEY`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`, `TUBEFORGE_API_TOKEN`) strictly in `.env` (gitignored) or your secret manager.
- Never hardcode credentials in scripts, prompts, job manifests, or logs.
- Use least-privilege OAuth scopes (`youtube.upload` and `youtube` only when uploading) and keep `live_upload=False` (dry-run mode) as the default until you explicitly approve publishing.
- Rotate OAuth refresh tokens and API keys immediately if a machine or `.env` file is ever exposed.

---

## 3. Web Dashboard & API Hardening

- **Localhost-Only Binding:** Docker Compose binds the studio dashboard strictly to `127.0.0.1:3000`. Do not expose the dashboard directly to the public internet without a reverse proxy, TLS, and strong authentication.
- **Optional API Token Authentication:** Set `TUBEFORGE_API_TOKEN` in `.env` to require `Authorization: Bearer <token>` (or `X-TubeForge-Token`) verified via constant-time comparison on all API endpoints.
- **CSRF & Origin Protection:** Mutating API requests (`POST`, `PATCH`, `DELETE`) verify matching `Origin` and `Host` headers.
- **Strict HTTP Security Headers:** `next.config.ts` applies `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `Permissions-Policy`, with `X-Powered-By` disabled.
- **Input & Path Containment:** All job IDs are validated against `^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$` and resolved paths are verified to stay strictly inside the configured `jobs/` directory. `PATCH` updates allowlist only user-editable script/SEO/publish fields—internal output file paths cannot be overwritten via API.
- **Safe Subprocess Execution:** The web runner executes Python via `child_process.spawn` with argument arrays (`shell: false`), strict stage allowlists, and an execution timeout.

---

## 4. Media Pipeline Hardening

- **SSRF-Safe Stock Media Downloads:** Pexels downloads strictly enforce `https://` URLs on trusted Pexels/Vimeo media hosts and cap file sizes.
- **SVG / XML Escaping:** All procedural scene cards and generated SVG thumbnails apply full HTML/XML attribute and entity escaping (`html.escape(..., quote=True)`).
- **Safe Dry-Run Defaults:** Upload and paid generation stages default to dry-run validation (`dry_run=True`) with explicit user confirmation required before spending credits or publishing live to YouTube.

---

## 5. Reporting a Vulnerability

If you discover a security issue in TubeForge, please open a private security advisory through GitHub Security Advisories rather than posting exploit details in a public issue.
