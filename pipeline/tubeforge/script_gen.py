from __future__ import annotations

import json
import os
import re

from tubeforge.models import SceneBeat, SeoPackage, VideoJob


def _offline_blueprint(job: VideoJob) -> tuple[SeoPackage, list[SceneBeat]]:
    topic = job.topic.strip()
    niche = job.niche.strip() or "Creator Economy"
    is_shorts = job.format == "shorts"
    target_sec = 10 if is_shorts else 16

    raw_beats = (
        [
            (
                "Scroll-Stopping Hook",
                f"Stop scrolling. Here is the exact {niche} system behind {topic} that most channels overlook.",
                f"{niche} neon workspace dark aesthetic",
                "energetic hook, crisp pacing",
            ),
            (
                "The Bottleneck",
                f"Creating videos manually takes hours across five tools, so most creators quit before momentum kicks in.",
                "video editing timeline monitor night",
                f"{job.tone}, conversational",
            ),
            (
                "Automated Pipeline",
                f"With structured beats, synced voiceovers, and dynamic captions, one idea turns into a publish-ready upload in minutes.",
                "futuristic studio dashboard analytics",
                f"{job.tone}, confident",
            ),
            (
                "Call to Action",
                f"Save this framework and subscribe for more {niche} automation breakdowns every week.",
                "minimalist creator desk warm lighting",
                "warm upbeat closing",
            ),
        ]
        if is_shorts
        else [
            (
                "01. Cold Open Hook",
                f"What if a single idea about {topic} could become a scripted, voiced, captioned, and scheduled YouTube video automatically?",
                f"{niche} modern studio sunrise",
                "intriguing hook, punchy delivery",
            ),
            (
                "02. Why Channels Burn Out",
                f"Most {niche} channels stall because scripting, voiceover recording, B-roll sourcing, and SEO packaging eat up an entire week.",
                "busy creator desk multiple monitors",
                f"{job.tone}, empathetic",
            ),
            (
                "03. Retention-First Scripting",
                "Every high-retention video opens with a clear promise in five seconds, resets visual attention every beat, and pays off its central hook.",
                "storyboard sketches studio table",
                f"{job.tone}, authoritative",
            ),
            (
                "04. Synced Voice & Captions",
                "Generating scene-by-scene audio lets the pipeline measure exact spoken lengths so subtitles and chapters stay locked to the millisecond.",
                "condenser microphone audio waveform studio",
                f"{job.tone}, crisp narration",
            ),
            (
                "05. Packaging for High CTR",
                "Pairing a bold three-word thumbnail headline with curiosity-driven title variants and structured chapters maximizes click-through rate.",
                "youtube analytics chart glowing screen",
                f"{job.tone}, sharp focus",
            ),
            (
                "06. Launch & Iterate",
                f"Schedule consistent uploads, inspect retention graphs, and subscribe to keep scaling your {niche} channel.",
                "city skyline golden hour timelapse",
                "warm closing call to action",
            ),
        ]
    )

    beats = [
        SceneBeat(
            index=i + 1,
            heading=heading,
            narration=narration,
            visual_query=query,
            voice_style=style,
            target_seconds=target_sec,
        )
        for i, (heading, narration, query, style) in enumerate(raw_beats)
    ]

    chapters = []
    elapsed = 0
    for beat in beats:
        mm, ss = divmod(elapsed, 60)
        chapters.append(f"{mm:02d}:{ss:02d} {beat.heading}")
        elapsed += beat.target_seconds

    headline_words = [w for w in re.split(r"\s+", topic) if w][:4]
    hashtag = re.sub(r"[^a-zA-Z0-9]", "", niche) or "YouTubeAutomation"
    seo = SeoPackage(
        title=f"{topic} #Shorts" if is_shorts else f"{topic} (Complete Guide)",
        alt_titles=[
            f"How {topic} Works in 2027",
            f"The {niche} Blueprint: {topic}",
        ],
        hook_text=beats[0].narration,
        description="\n".join(
            [
                f"A structured {niche} breakdown of {topic}, built with TubeForge.",
                "",
                "Chapters:",
                *chapters,
                "",
                f"#{hashtag} #YouTubeAutomation #FacelessYouTube",
            ]
        ),
        tags=[
            topic.lower(),
            niche.lower(),
            "youtube automation",
            "faceless youtube",
            "video workflow",
            "youtube shorts" if is_shorts else "youtube strategy",
        ],
        chapters=chapters,
        thumbnail_headline=" ".join(headline_words).upper() or "YOUTUBE AUTOMATION",
    )
    return seo, beats


def generate_script_and_seo(job: VideoJob) -> str:
    """Generate script beats & SEO metadata via Gemini (gemini-helium) or deterministic fallback."""
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            beat_count = 4 if job.format == "shorts" else 6
            prompt = (
                f"Create a YouTube faceless video production blueprint in strict JSON.\n"
                f"Format: {'9:16 45s Short' if job.format == 'shorts' else '16:9 2-minute video'}\n"
                f"Topic: {job.topic}\n"
                f"Niche: {job.niche}\n"
                f"Tone: {job.tone}\n"
                f"Return {beat_count} scene beats with heading, narration, visualQuery, voiceStyle, targetSeconds "
                f"and an seo object with title, altTitles, hookText, description, tags, thumbnailHeadline."
            )
            interaction = client.interactions.create(
                model="gemini-helium",
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "seo": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string"},
                                    "altTitles": {"type": "array", "items": {"type": "string"}},
                                    "hookText": {"type": "string"},
                                    "description": {"type": "string"},
                                    "tags": {"type": "array", "items": {"type": "string"}},
                                    "thumbnailHeadline": {"type": "string"},
                                },
                                "required": [
                                    "title",
                                    "altTitles",
                                    "hookText",
                                    "description",
                                    "tags",
                                    "thumbnailHeadline",
                                ],
                            },
                            "beats": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "heading": {"type": "string"},
                                        "narration": {"type": "string"},
                                        "visualQuery": {"type": "string"},
                                        "voiceStyle": {"type": "string"},
                                        "targetSeconds": {"type": "integer"},
                                    },
                                    "required": [
                                        "heading",
                                        "narration",
                                        "visualQuery",
                                        "voiceStyle",
                                        "targetSeconds",
                                    ],
                                },
                            },
                        },
                        "required": ["seo", "beats"],
                    },
                },
            )
            if interaction.output_text:
                parsed = json.loads(interaction.output_text)
                beats = [
                    SceneBeat.from_dict({**b, "index": i + 1})
                    for i, b in enumerate(parsed["beats"])
                ]
                elapsed = 0
                chapters = []
                for beat in beats:
                    mm, ss = divmod(elapsed, 60)
                    chapters.append(f"{mm:02d}:{ss:02d} {beat.heading}")
                    elapsed += max(4, beat.target_seconds)
                seo = SeoPackage.from_dict({**parsed["seo"], "chapters": chapters})
                job.seo = seo
                job.beats = beats
                job.log(f"Generated {len(beats)} beats & SEO via gemini-helium.")
                return "gemini-helium"
        except Exception as exc:
            job.log(f"Gemini script generation unavailable ({exc}); using offline blueprint.")

    seo, beats = _offline_blueprint(job)
    job.seo = seo
    job.beats = beats
    job.log(f"Generated {len(beats)} beats & SEO via offline template.")
    return "offline-template"
