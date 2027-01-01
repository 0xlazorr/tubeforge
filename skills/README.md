# TubeForge AI Agent Skills Catalog

Portable, platform-agnostic **Agent Skills** for end-to-end YouTube video production and automation. Every skill follows the open `SKILL.md` standard (`name` + `description` YAML frontmatter + progressive disclosure) and works across **Antigravity**, **Claude Code**, **Gemini CLI**, **Codex**, **Cursor**, and other AI agent platforms.

---

## Included Skills

| Skill | Folder | Best For |
| :--- | :--- | :--- |
| `youtube-production-rules` | [youtube-production-rules/SKILL.md](youtube-production-rules/SKILL.md) | Master production order, runtime caps, Shot Lifecycle FSM, 2-Strike cap, Tier 0 static budget strategy, and CSV log schemas |
| `youtube-script-and-seo` | [youtube-script-and-seo/SKILL.md](youtube-script-and-seo/SKILL.md) | Staged screenwriting (Concept -> Story Bible -> Scene Plan -> Script -> 30s POC), 10-point `ScriptCheck`, high-CTR titles, chapters & tags |
| `youtube-character-consistency` | [youtube-character-consistency/SKILL.md](youtube-character-consistency/SKILL.md) | Priority 1 IP & Brand Originality Gate, original 2D/3D anime & family-animation modes, Locked Character Sheet, 7-view pack, 6-panel continuity deck & [Character Prompt Kit](youtube-character-consistency/references/character-prompt-kit.md) |
| `youtube-video-motion-craft` | [youtube-video-motion-craft/SKILL.md](youtube-video-motion-craft/SKILL.md) | Single-beat image-to-video motion prompts, 12 defect repairs, 2-Strike fallback, 8-point cut-matching handoff audit & Theme/World Bible lock |
| `youtube-automation-pipeline` | [youtube-automation-pipeline/SKILL.md](youtube-automation-pipeline/SKILL.md) | TTS voiceover, frame-synced SRT/ASS captions, stock B-roll, FFmpeg 16:9 & 9:16 assembly, thumbnail specs, privacy/IP compliance audit & YouTube upload prep |

---

## Installing Into Your AI Platform

### Antigravity / Gemini CLI (Project-Scoped)
```bash
mkdir -p .agents/skills
cp -R path/to/tubeforge/skills/* .agents/skills/
```

### Antigravity / Gemini CLI (Global)
```bash
mkdir -p ~/.gemini/config/skills
cp -R path/to/tubeforge/skills/* ~/.gemini/config/skills/
```

### Claude Code
```bash
mkdir -p .claude/skills
cp -R path/to/tubeforge/skills/* .claude/skills/
```

### Open Agent Skills CLI
```bash
npx skills add 0xlazorr/tubeforge
```

### Any Other AI Platform (ChatGPT, Codex, Cursor, Custom Agents)
Load [AGENTS.md](../AGENTS.md) as your workspace rulebook and attach whichever `skills/<skill-name>/SKILL.md` matches the stage you are running.

---

## Adding a New Skill

1. Create `skills/<kebab-case-name>/SKILL.md` with valid YAML frontmatter (`name:` matching the folder name, plus a clear `description:`).
2. Put optional long templates inside `skills/<kebab-case-name>/references/`.
3. Never include real personal names, emails, local filesystem paths, API keys, or copyrighted studio/franchise names.
4. Validate with:
   ```bash
   python3 scripts/tubeforge_audit.py validate-skills skills
   ```
