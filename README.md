# TubeForge — AI Agent Skills for YouTube Automation

**TubeForge** is a lightweight, security-hardened pack of **portable AI Agent Skills**, production rulebooks, and a zero-dependency audit script for end-to-end YouTube video production and animation workflows.

No website. No server. No bloat. Drop these skills straight into **Antigravity**, **Claude Code**, **Gemini CLI**, **Codex**, **Cursor**, or any AI workflow to enforce disciplined scripts, IP-safe character consistency, clean motion prompting, cut-matching audits, budget gates, and zero-PII publishing hygiene.

---

## Included Skills (`skills/`)

| Skill | Purpose |
| :--- | :--- |
| [youtube-production-rules](skills/youtube-production-rules/SKILL.md) | Master production order, runtime caps (`< 20 min` / `<= 60s` Shorts), Shot Lifecycle FSM, 2-Strike cap, Tier 0 static budget rule (30%), dry-run cost gates, and 5 standard CSV log schemas |
| [youtube-script-and-seo](skills/youtube-script-and-seo/SKILL.md) | Staged screenwriting (Concept -> Story Bible -> Value-Shift Scene Plan -> Partitioned Script -> 30s POC), 10-point `ScriptCheck` audit, high-CTR titles, chapters, descriptions & tags |
| [youtube-character-consistency](skills/youtube-character-consistency/SKILL.md) | Priority 1 **IP & Brand Originality Gate**, original 2D/3D anime & family-animation modes, Locked Character Sheet, 7-view separated character pack, 6-panel continuity deck & [Character Prompt Kit](skills/youtube-character-consistency/references/character-prompt-kit.md) |
| [youtube-video-motion-craft](skills/youtube-video-motion-craft/SKILL.md) | Single-beat image-to-video motion rules, 12 defect repairs, 2-Strike fallback, 8-point cut-matching handoff audit, FFmpeg last-frame chaining & Theme/World Bible lock |
| [youtube-automation-pipeline](skills/youtube-automation-pipeline/SKILL.md) | Audio-first TTS synthesis, frame-synced `.srt`/`.ass` captions, stock B-roll rights logging, FFmpeg 16:9 & 9:16 assembly, thumbnail specs, privacy/IP audit & YouTube Data API v3 upload hygiene |

Also included at the repository root:
- [AGENTS.md](AGENTS.md) — Compact always-on studio rulebook, Shot Lifecycle FSM, and skill router
- [GEMINI.md](GEMINI.md) — CLI & hybrid cloud/local automation trigger playbook
- [SECURITY.md](SECURITY.md) — Security, privacy, prompt-injection, and zero-PII policy
- [scripts/tubeforge_audit.py](scripts/tubeforge_audit.py) — Zero-dependency Python 3 CLI for IP/privacy auditing, project workspace scaffolding, and `SKILL.md` validation

---

## Quick Install Into Your AI Platform

### Option 1: Agent Skills CLI (Cross-Platform)
```bash
npx skills add 0xlazorr/tubeforge
```

### Option 2: Antigravity / Gemini CLI
```bash
# Project-scoped (inside your video workspace)
git clone https://github.com/0xlazorr/tubeforge.git /tmp/tubeforge
mkdir -p .agents/skills
cp -R /tmp/tubeforge/skills/* .agents/skills/
cp /tmp/tubeforge/AGENTS.md /tmp/tubeforge/GEMINI.md .
```

Or install globally across all workspaces:
```bash
mkdir -p ~/.gemini/config/skills
cp -R /tmp/tubeforge/skills/* ~/.gemini/config/skills/
```

### Option 3: Claude Code
```bash
mkdir -p .claude/skills
cp -R /tmp/tubeforge/skills/* .claude/skills/
```

### Option 4: Cursor / Codex / ChatGPT / Any AI Tool
Clone the repository and point your agent or custom instructions to [AGENTS.md](AGENTS.md) plus any `skills/<name>/SKILL.md` file needed for your current production stage.

---

## Using the Built-In Security & Compliance CLI

No `pip install` or third-party dependencies required — runs on standard Python 3.9+:

```bash
# 1. Scaffold a new isolated, gitignored project workspace + all 5 CSV logs
python3 scripts/tubeforge_audit.py init-project my-first-video

# 2. Audit any script, prompt, caption file, or project folder for IP & privacy leaks
python3 scripts/tubeforge_audit.py audit projects/my-first-video

# 3. Validate all SKILL.md files (frontmatter, links, zero personal leaks)
python3 scripts/tubeforge_audit.py validate-skills skills
```

---

## Security & Privacy By Design

- **Zero Personal Data:** Skills contain zero real names, emails, local paths, private project references, or embedded credentials.
- **Automated Privacy & Secret Guard:** `tubeforge_audit.py` and GitHub Actions CI block personal home paths (`/Users/...`, `/home/...`), email addresses, API keys, OAuth tokens, and private keys.
- **Priority 1 IP & Brand Originality Gate:** Flags copyrighted studio/franchise references in prompts and scripts before generation or publishing.
- **No Hidden Execution:** Pure markdown skills + auditable stdlib-only Python helper scripts (zero third-party runtime dependencies).

See [SECURITY.md](SECURITY.md) for full details.

---

## Repository Layout

```text
tubeforge/
├── AGENTS.md                                      # Always-on rulebook, Shot FSM & skill router
├── GEMINI.md                                      # CLI & hybrid automation trigger playbook
├── SECURITY.md                                    # Security, privacy & zero-PII policy
├── skills/
│   ├── README.md                                  # Skill catalog & installation guide
│   ├── youtube-production-rules/SKILL.md
│   ├── youtube-script-and-seo/SKILL.md
│   ├── youtube-character-consistency/
│   │   ├── SKILL.md
│   │   └── references/character-prompt-kit.md
│   ├── youtube-video-motion-craft/SKILL.md
│   └── youtube-automation-pipeline/SKILL.md
├── scripts/
│   ├── tubeforge_audit.py                         # Zero-dependency IP/privacy auditor & scaffolder
│   └── test_tubeforge_audit.py                    # Automated unit & security test suite
└── .github/workflows/ci.yml                       # Automated skill validation, tests & leak scan
```

## License

MIT © 2027 TubeForge Contributors
