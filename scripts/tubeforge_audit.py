#!/usr/bin/env python3
"""TubeForge Security, Privacy, IP Originality & Skill Validation CLI (stdlib only)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

# Priority 1: IP & Brand Originality Gate — copyrighted studio/franchise/brand anchors
PROHIBITED_IP_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Disney", re.compile(r"\bdisney\b", re.IGNORECASE)),
    ("Pixar", re.compile(r"\bpixar\b", re.IGNORECASE)),
    ("Studio Ghibli", re.compile(r"\bghibli\b", re.IGNORECASE)),
    ("Marvel", re.compile(r"\bmarvel\b", re.IGNORECASE)),
    ("Bandai", re.compile(r"\bbandai\b", re.IGNORECASE)),
    ("Sunrise Studio", re.compile(r"\bsunrise\s+studio\b", re.IGNORECASE)),
    ("DreamWorks", re.compile(r"\bdreamworks\b", re.IGNORECASE)),
    ("Nintendo", re.compile(r"\bnintendo\b", re.IGNORECASE)),
    ("Pokemon", re.compile(r"\bpok[eé]mon\b", re.IGNORECASE)),
    ("Naruto", re.compile(r"\bnaruto\b", re.IGNORECASE)),
    ("Dragon Ball", re.compile(r"\bdragon\s+ball\b", re.IGNORECASE)),
    ("One Piece", re.compile(r"\bone\s+piece\b", re.IGNORECASE)),
    ("Coca-Cola", re.compile(r"\bcoca[- ]cola\b", re.IGNORECASE)),
    ("Nike", re.compile(r"\bnike\b", re.IGNORECASE)),
    ("Adidas", re.compile(r"\badidas\b", re.IGNORECASE)),
)

# Privacy & Secret Leak Guard — detects PII, local home paths, and credentials
PRIVACY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("macos_home_path", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("linux_home_path", re.compile(r"/home/[A-Za-z0-9._-]+")),
    ("windows_home_path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b")),
    (
        "github_token",
        re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    ),
    ("oauth_bearer", re.compile(r"\bya29\.[0-9A-Za-z_-]{20,}\b")),
    ("secret_api_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
)

ALLOWED_DOC_PLACEHOLDERS = frozenset({"/Users/...", "/home/..."})

CSV_SCHEMAS: dict[str, str] = {
    "production.csv": "Shot,In,Out,Reference,Motion,Screen direction,Take,Cost,Issue,Fix,Approved\n",
    "continuity.csv": "Character,Reference file,Face anchors,Silhouette,Outfit version,Prop hand,Palette,Light direction,Last pose,Next pose,Intentional changes\n",
    "sound.csv": "Cue,In,Out,Layer,Source,Fade,Priority,License\n",
    "credits.csv": "Date,Tool,Model,Resolution,Seconds,Outputs,Cost per output,Total credits,Remaining,Reset,Notes\n",
    "rights.csv": "Asset,Source URL,Creator,License,Permission evidence,Attribution,Commercial use,Date checked,Project\n",
}

SHOT_FSM_TRANSITIONS: dict[str, tuple[str, ...]] = {
    "Planned": ("Still Drafted",),
    "Still Drafted": ("Still Approved", "Still Rejected"),
    "Still Rejected": ("Still Drafted",),
    "Still Approved": ("Static Locked", "Motion Generated (S1)"),
    "Motion Generated (S1)": ("Inspected (S1)",),
    "Inspected (S1)": ("Locked", "Motion Rejected (S1)"),
    "Motion Rejected (S1)": ("Motion Generated (S2)",),
    "Motion Generated (S2)": ("Inspected (S2)",),
    "Inspected (S2)": ("Locked", "Static Locked"),
    "Static Locked": (),
    "Locked": (),
}

TEXT_EXTENSIONS = frozenset({".md", ".txt", ".json", ".srt", ".ass", ".csv", ".yaml", ".yml", ".fountain"})
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


@dataclass
class ShotFSM:
    shot_id: str
    tier: int = 1
    state: str = "Planned"
    strikes: int = 0
    history: list[str] = field(default_factory=lambda: ["Planned"])

    def transition(self, next_state: str, note: str = "") -> str:
        allowed = SHOT_FSM_TRANSITIONS.get(self.state, ())
        if next_state not in allowed:
            raise ValueError(
                f"Illegal transition for {self.shot_id}: {self.state!r} -> {next_state!r} "
                f"(allowed: {allowed})"
            )
        if self.tier == 0 and self.state == "Still Approved" and next_state != "Static Locked":
            raise ValueError(
                f"Tier 0 shot {self.shot_id} must transition directly to 'Static Locked' (0 video credits)."
            )
        if next_state == "Motion Rejected (S1)":
            self.strikes = 1
        elif self.state == "Inspected (S2)" and next_state == "Static Locked":
            self.strikes = 2
        self.state = next_state
        self.history.append(f"{next_state} ({note})" if note else next_state)
        return self.state


def audit_text_ip_safety(text: str) -> list[str]:
    return [label for label, rx in PROHIBITED_IP_PATTERNS if rx.search(text)]


def audit_text_privacy(text: str) -> list[str]:
    hits: list[str] = []
    for label, rx in PRIVACY_PATTERNS:
        for match in rx.finditer(text):
            if match.group(0) in ALLOWED_DOC_PLACEHOLDERS:
                continue
            hits.append(label)
            break
    return hits


def audit_path(target: Path) -> dict[str, Any]:
    target = target.resolve()
    if not target.exists():
        raise FileNotFoundError(f"Path not found: {target}")

    files = (
        [target]
        if target.is_file()
        else sorted(
            p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_EXTENSIONS
        )
    )

    ip_violations: list[dict[str, Any]] = []
    privacy_violations: list[dict[str, Any]] = []
    total_words = 0

    for fp in files:
        try:
            content = fp.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = fp.name if target.is_file() else fp.relative_to(target).as_posix()
        total_words += len(content.split())

        ip_hits = audit_text_ip_safety(content)
        if ip_hits:
            ip_violations.append({"file": rel, "matches": ip_hits})

        priv_hits = audit_text_privacy(content)
        if priv_hits:
            privacy_violations.append({"file": rel, "matches": priv_hits})

    ip_gate = "FAIL" if ip_violations else "PASS"
    privacy_gate = "FAIL" if privacy_violations else "PASS"

    return {
        "filesScanned": len(files),
        "passed": ip_gate == "PASS" and privacy_gate == "PASS",
        "ipGate": ip_gate,
        "privacyGate": privacy_gate,
        "ipViolations": ip_violations,
        "privacyViolations": privacy_violations,
        "wordCount": total_words,
        "estimatedSecondsAt140Wpm": round((total_words / 140.0) * 60.0, 1) if total_words else 0.0,
    }


def init_project(slug: str, out_root: Path) -> Path:
    if not SLUG_RE.fullmatch(slug):
        raise ValueError(
            f"Invalid project slug {slug!r}. Use lowercase kebab-case (a-z, 0-9, hyphens, max 64 chars)."
        )
    root = out_root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    proj = (root / slug).resolve()
    if proj.parent != root:
        raise ValueError(f"Path containment violation for slug: {slug!r}")

    for sub in ("assets/references", "script", "queue", "renders", "logs"):
        (proj / sub).mkdir(parents=True, exist_ok=True)

    defaults = {
        "README.md": f"# {slug}\n\n- **Format:** 16:9 (`1920x1080`, `24 fps` CFR)\n- **Target Runtime:** 16–19 min (or Shorts <= 60s)\n- **Status:** Concept\n",
        "characters.md": "# Locked Character Sheets\n\nRecord `IP-Safety Sign-Off: PASS / FAIL` and exact visual anchors for every character before generating stills.\n",
        "style-bible.md": "# Theme & World Bible\n\n- **Palette (3 main + 1 accent):** TBD\n- **Lighting Grammar:** TBD\n- **Lens & Camera Baseline:** 35mm cinematic feel\n- **Physics Rules:** Honest weight, inertia, wind lag on hair and cloth\n",
    }
    for name, body in defaults.items():
        fp = proj / name
        if not fp.exists():
            fp.write_text(body, encoding="utf-8")

    for csv_name, header in CSV_SCHEMAS.items():
        fp = proj / "logs" / csv_name
        if not fp.exists():
            fp.write_text(header, encoding="utf-8")

    return proj


def _parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    fm: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def validate_skills(skills_dir: Path) -> dict[str, Any]:
    root = skills_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Skills directory not found: {root}")

    skill_files = sorted(root.glob("*/SKILL.md"))
    errors: list[str] = []
    checked: list[str] = []

    if not skill_files:
        errors.append("No skills/*/SKILL.md files found.")

    for sf in skill_files:
        folder_name = sf.parent.name
        text = sf.read_text(encoding="utf-8")
        fm = _parse_frontmatter(text)
        checked.append(folder_name)

        if fm.get("name") != folder_name:
            errors.append(f"{folder_name}/SKILL.md: frontmatter 'name' ({fm.get('name')!r}) must match folder name.")
        if not fm.get("description") or len(fm["description"]) < 20:
            errors.append(f"{folder_name}/SKILL.md: frontmatter 'description' is missing or too short.")

        priv = audit_text_privacy(text)
        if priv:
            errors.append(f"{folder_name}/SKILL.md: privacy leak detected ({', '.join(priv)}).")

        ip = audit_text_ip_safety(text)
        if ip:
            errors.append(f"{folder_name}/SKILL.md: prohibited IP anchor detected ({', '.join(ip)}).")

        for raw_link in MARKDOWN_LINK_RE.findall(text):
            if raw_link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = (sf.parent / raw_link.split("#", 1)[0]).resolve()
            if not target.exists():
                errors.append(f"{folder_name}/SKILL.md: broken relative link -> {raw_link}")

    return {
        "passed": len(errors) == 0,
        "skillsChecked": checked,
        "errors": errors,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tubeforge_audit",
        description="TubeForge — Zero-dependency YouTube skills validator, IP/privacy auditor & project scaffolder",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Scan a file or project folder for IP & privacy violations")
    p_audit.add_argument("path", help="File or directory to audit")

    p_init = sub.add_parser("init-project", help="Scaffold an isolated local project workspace + 5 CSV logs")
    p_init.add_argument("slug", help="Lowercase kebab-case project slug")
    p_init.add_argument("--out", default="projects", help="Parent directory (default: ./projects)")

    p_val = sub.add_parser("validate-skills", help="Validate all skills/*/SKILL.md files")
    p_val.add_argument("skills_dir", nargs="?", default="skills", help="Path to skills directory")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "audit":
        report = audit_path(Path(args.path))
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    if args.command == "init-project":
        proj = init_project(args.slug, Path(args.out))
        print(json.dumps({"created": proj.name, "logs": sorted(CSV_SCHEMAS.keys())}, indent=2))
        return 0
    if args.command == "validate-skills":
        report = validate_skills(Path(args.skills_dir))
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
