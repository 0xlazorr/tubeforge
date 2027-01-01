from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from tubeforge.models import VideoJob

# Priority 1: IP & Brand Originality Gate — prohibited studio/franchise anchors in prompts/metadata
PROHIBITED_IP_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Disney", re.compile(r"\bdisney\b", re.IGNORECASE)),
    ("Pixar", re.compile(r"\bpixar\b", re.IGNORECASE)),
    ("Studio Ghibli", re.compile(r"\bghibli\b", re.IGNORECASE)),
    ("Marvel", re.compile(r"\bmarvel\b", re.IGNORECASE)),
    ("Bandai", re.compile(r"\bbandai\b", re.IGNORECASE)),
    ("Sunrise", re.compile(r"\bsunrise\s+studio\b", re.IGNORECASE)),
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

# Privacy & Secret Leak Guard — catches PII, local home paths, and credentials before publish/export
PRIVACY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("macos_home_path", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("linux_home_path", re.compile(r"/home/[A-Za-z0-9._-]+")),
    ("windows_home_path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b")),
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("oauth_bearer", re.compile(r"\bya29\.[0-9A-Za-z_-]{20,}\b")),
    ("secret_api_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
)

# Standard CSV log schemas from docs/PRODUCTION_RULES.md
CSV_SCHEMAS: dict[str, str] = {
    "production.csv": "Shot,In,Out,Reference,Motion,Screen direction,Take,Cost,Issue,Fix,Approved\n",
    "continuity.csv": "Character,Reference file,Face anchors,Silhouette,Outfit version,Prop hand,Palette,Light direction,Last pose,Next pose,Intentional changes\n",
    "sound.csv": "Cue,In,Out,Layer,Source,Fade,Priority,License\n",
    "credits.csv": "Date,Tool,Model,Resolution,Seconds,Outputs,Cost per output,Total credits,Remaining,Reset,Notes\n",
    "rights.csv": "Asset,Source URL,Creator,License,Permission evidence,Attribution,Commercial use,Date checked,Project\n",
}

# Explicit Shot Lifecycle Finite State Machine (FSM) with 2-Strike Cap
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
                f"Illegal shot FSM transition for {self.shot_id}: {self.state!r} -> {next_state!r} "
                f"(allowed: {allowed})"
            )
        if self.tier == 0 and self.state == "Still Approved" and next_state != "Static Locked":
            raise ValueError(
                f"Tier 0 shot {self.shot_id} must route directly to 'Static Locked' (0 video credits)."
            )
        if next_state == "Motion Rejected (S1)":
            self.strikes = 1
        elif self.state == "Inspected (S2)" and next_state == "Static Locked":
            self.strikes = 2
        self.state = next_state
        self.history.append(f"{next_state} ({note})" if note else next_state)
        return self.state


def audit_text_ip_safety(text: str) -> list[str]:
    """Return prohibited copyrighted studio/franchise/brand anchors found in text."""
    hits: list[str] = []
    for label, pattern in PROHIBITED_IP_PATTERNS:
        if pattern.search(text):
            hits.append(label)
    return hits


def audit_text_privacy(text: str) -> list[str]:
    """Return privacy/PII/secret leak categories detected in text."""
    hits: list[str] = []
    for label, pattern in PRIVACY_PATTERNS:
        if pattern.search(text):
            hits.append(label)
    return hits


def init_production_logs(logs_dir: Path) -> list[Path]:
    """Create the 5 standard production CSV logs if they do not yet exist."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []
    for filename, header in CSV_SCHEMAS.items():
        fp = logs_dir / filename
        if not fp.exists():
            fp.write_text(header, encoding="utf-8")
            created.append(fp)
    return created


def audit_job(job: VideoJob) -> dict[str, Any]:
    """Audit a VideoJob against TubeForge IP originality, privacy/security, and pacing rules."""
    ip_violations: list[dict[str, Any]] = []
    privacy_violations: list[dict[str, Any]] = []
    warnings: list[str] = []

    fields_to_check: list[tuple[str, str]] = [
        ("topic", job.topic),
        ("niche", job.niche),
        ("seo.title", job.seo.title),
        ("seo.description", job.seo.description),
        ("seo.thumbnailHeadline", job.seo.thumbnail_headline),
        ("seo.tags", " ".join(job.seo.tags)),
    ]
    for beat in job.beats:
        fields_to_check.append((f"beats[{beat.index}].heading", beat.heading))
        fields_to_check.append((f"beats[{beat.index}].narration", beat.narration))
        fields_to_check.append((f"beats[{beat.index}].visualQuery", beat.visual_query))
        if not beat.visual_query.strip():
            warnings.append(f"Beat {beat.index} is missing a visual cue (fails mute-test readability).")

    for field_name, content in fields_to_check:
        if not content:
            continue
        ip_hits = audit_text_ip_safety(content)
        if ip_hits:
            ip_violations.append({"field": field_name, "matches": ip_hits})
        priv_hits = audit_text_privacy(content)
        if priv_hits:
            privacy_violations.append({"field": field_name, "matches": priv_hits})

    total_words = sum(len(b.narration.split()) for b in job.beats)
    estimated_seconds = round((total_words / 140.0) * 60.0, 1) if total_words else 0.0

    if job.format == "shorts" and estimated_seconds > 60.0:
        warnings.append(
            f"Estimated Shorts runtime ({estimated_seconds}s at 140 WPM) exceeds 60s limit."
        )
    if job.format == "long" and estimated_seconds > 1200.0:
        warnings.append(
            f"Estimated standalone runtime ({estimated_seconds}s) exceeds 20-minute cap; split into playlist episodes."
        )

    ip_gate = "FAIL" if ip_violations else "PASS"
    privacy_gate = "FAIL" if privacy_violations else "PASS"
    passed = ip_gate == "PASS" and privacy_gate == "PASS"

    return {
        "jobId": job.id,
        "passed": passed,
        "ipGate": ip_gate,
        "privacyGate": privacy_gate,
        "ipViolations": ip_violations,
        "privacyViolations": privacy_violations,
        "warnings": warnings,
        "wordCount": total_words,
        "estimatedSecondsAt140Wpm": estimated_seconds,
    }
