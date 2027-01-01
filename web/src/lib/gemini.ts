import { GoogleGenAI } from "@google/genai";
import type { SceneBeat, SeoPackage, VideoFormat } from "@/types/job";

export interface GeneratedBlueprint {
  seo: SeoPackage;
  beats: SceneBeat[];
  provider: "gemini-helium" | "offline-template";
}

function buildOfflineBlueprint(
  topic: string,
  niche: string,
  format: VideoFormat,
  tone: string
): GeneratedBlueprint {
  const cleanTopic = topic.trim();
  const isShorts = format === "shorts";
  const beatCount = isShorts ? 4 : 6;
  const targetSec = isShorts ? 11 : 18;

  const beatTemplates = isShorts
    ? [
        {
          heading: "Scroll-Stopping Hook",
          narration: `Stop scrolling—most creators in ${niche} completely miss what makes ${cleanTopic} work in 2027.`,
          visualQuery: `${niche} studio neon closeup`,
          voiceStyle: "energetic hook, crisp pacing",
        },
        {
          heading: "The Core Insight",
          narration: `Instead of guessing topics manually, pair a repeatable retention framework with automated scripting, voiceovers, and scheduled publishing.`,
          visualQuery: `creator editing video timeline dark desk`,
          voiceStyle: `${tone}, confident`,
        },
        {
          heading: "Real-World Execution",
          narration: `Break every script into visual beats, sync word-accurate captions, and test two curiosity-gap titles before hitting schedule.`,
          visualQuery: `analytics dashboard growth chart screen`,
          voiceStyle: `${tone}, clear and direct`,
        },
        {
          heading: "Loop CTA",
          narration: `Save this workflow and subscribe for the next breakdown on scaling faceless channels fast.`,
          visualQuery: `minimalist subscribe animation studio light`,
          voiceStyle: "warm upbeat call to action",
        },
      ]
    : [
        {
          heading: "01. Cold Open Hook",
          narration: `What if you could turn a single idea about ${cleanTopic} into a fully edited, captioned, and scheduled YouTube upload in minutes?`,
          visualQuery: `${niche} cinematic workspace sunrise`,
          voiceStyle: "intriguing, punchy hook",
        },
        {
          heading: "02. Why Most Channels Stall",
          narration: `Most ${niche} channels burn out because scripting, voice recording, caption timing, and metadata optimization all happen in disconnected tools.`,
          visualQuery: `overwhelmed desk multiple screens dark mood`,
          voiceStyle: `${tone}, empathetic`,
        },
        {
          heading: "03. The Retention Blueprint",
          narration: `High-performing videos open with a clear promise in the first five seconds, deliver visual pattern interrupts every fifteen seconds, and pay off every open loop.`,
          visualQuery: `storyboard notebook sketch modern studio`,
          voiceStyle: `${tone}, authoritative`,
        },
        {
          heading: "04. Automating Voice & Captions",
          narration: `By generating scene-by-scene narration audio and calculating exact frame timestamps automatically, your subtitles lock seamlessly to every spoken phrase.`,
          visualQuery: `audio waveform microphone recording studio`,
          voiceStyle: `${tone}, crisp narration`,
        },
        {
          heading: "05. Packaging for High CTR",
          narration: `Before uploading, align your thumbnail headline, curiosity-driven title, keyword-rich description, and chapter markers so YouTube knows exactly who should see it.`,
          visualQuery: `video analytics monitor glowing studio`,
          voiceStyle: `${tone}, focused`,
        },
        {
          heading: "06. Next Steps & CTA",
          narration: `Start with one repeatable weekly template, track average view duration, and subscribe to follow the full ${niche} automation series.`,
          visualQuery: `creator smiling camera sunset city`,
          voiceStyle: "warm closing call to action",
        },
      ];

  const beats: SceneBeat[] = beatTemplates.slice(0, beatCount).map((b, idx) => ({
    index: idx + 1,
    heading: b.heading,
    narration: b.narration,
    visualQuery: b.visualQuery,
    voiceStyle: b.voiceStyle,
    targetSeconds: targetSec,
  }));

  const shortHeadline = cleanTopic
    .split(/\s+/)
    .slice(0, 4)
    .join(" ")
    .toUpperCase();

  const chapters = beats.map((b, i) => {
    const startSec = i * targetSec;
    const mm = String(Math.floor(startSec / 60)).padStart(2, "0");
    const ss = String(startSec % 60).padStart(2, "0");
    return `${mm}:${ss} ${b.heading}`;
  });

  const seo: SeoPackage = {
    title: isShorts
      ? `${cleanTopic} #Shorts`
      : `${cleanTopic} (Complete Automated Breakdown)`,
    altTitles: [
      `How ${cleanTopic} Actually Works in 2027`,
      `The ${niche} System Nobody Talks About: ${cleanTopic}`,
    ],
    hookText: beats[0]?.narration ?? cleanTopic,
    description: [
      `In this video, we break down ${cleanTopic} for ${niche} creators using an automated, retention-first production workflow.`,
      "",
      "Chapters:",
      ...chapters,
      "",
      `#${niche.replace(/[^a-zA-Z0-9]/g, "")} #YouTubeAutomation #ContentCreation`,
    ].join("\n"),
    tags: [
      cleanTopic.toLowerCase(),
      niche.toLowerCase(),
      "youtube automation",
      "faceless youtube channel",
      "video workflow",
      isShorts ? "youtube shorts" : "youtube growth",
    ],
    chapters,
    thumbnailHeadline: shortHeadline || "AUTOMATE YOUTUBE",
  };

  return { seo, beats, provider: "offline-template" };
}

export async function generateVideoBlueprint(params: {
  topic: string;
  niche: string;
  format: VideoFormat;
  tone: string;
}): Promise<GeneratedBlueprint> {
  const apiKey = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
  if (!apiKey) {
    return buildOfflineBlueprint(
      params.topic,
      params.niche,
      params.format,
      params.tone
    );
  }

  try {
    const ai = new GoogleGenAI({ apiKey });
    const beatCount = params.format === "shorts" ? 4 : 6;
    const prompt = [
      `You are an elite YouTube retention strategist and faceless video producer.`,
      `Create a complete JSON production blueprint for a ${params.format === "shorts" ? "45-second 9:16 YouTube Short" : "2-minute 16:9 YouTube video"}.`,
      `Topic: ${params.topic}`,
      `Niche: ${params.niche}`,
      `Tone: ${params.tone}`,
      `Return exactly ${beatCount} scene beats with spoken narration, Pexels B-roll search queries, voice delivery style cues, high-CTR SEO title + 2 alt titles, thumbnail headline (max 4 words), YouTube description, and 6-10 tags.`,
    ].join("\n");

    const interaction = await ai.interactions.create({
      model: "gemini-helium",
      input: prompt,
      response_format: {
        type: "text",
        mime_type: "application/json",
        schema: {
          type: "object",
          properties: {
            seo: {
              type: "object",
              properties: {
                title: { type: "string" },
                altTitles: { type: "array", items: { type: "string" } },
                hookText: { type: "string" },
                description: { type: "string" },
                tags: { type: "array", items: { type: "string" } },
                thumbnailHeadline: { type: "string" },
              },
              required: [
                "title",
                "altTitles",
                "hookText",
                "description",
                "tags",
                "thumbnailHeadline",
              ],
            },
            beats: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  heading: { type: "string" },
                  narration: { type: "string" },
                  visualQuery: { type: "string" },
                  voiceStyle: { type: "string" },
                  targetSeconds: { type: "number" },
                },
                required: [
                  "heading",
                  "narration",
                  "visualQuery",
                  "voiceStyle",
                  "targetSeconds",
                ],
              },
            },
          },
          required: ["seo", "beats"],
        },
      },
    });

    const rawText = interaction.output_text;
    if (!rawText) {
      return buildOfflineBlueprint(
        params.topic,
        params.niche,
        params.format,
        params.tone
      );
    }

    const parsed = JSON.parse(rawText) as {
      seo: Omit<SeoPackage, "chapters">;
      beats: Omit<SceneBeat, "index">[];
    };

    let elapsed = 0;
    const beats: SceneBeat[] = parsed.beats.map((b, i) => ({
      index: i + 1,
      heading: b.heading,
      narration: b.narration,
      visualQuery: b.visualQuery,
      voiceStyle: b.voiceStyle,
      targetSeconds: Math.max(4, Math.round(b.targetSeconds || 12)),
    }));

    const chapters = beats.map((b) => {
      const mm = String(Math.floor(elapsed / 60)).padStart(2, "0");
      const ss = String(elapsed % 60).padStart(2, "0");
      elapsed += b.targetSeconds;
      return `${mm}:${ss} ${b.heading}`;
    });

    return {
      seo: {
        ...parsed.seo,
        chapters,
      },
      beats,
      provider: "gemini-helium",
    };
  } catch {
    return buildOfflineBlueprint(
      params.topic,
      params.niche,
      params.format,
      params.tone
    );
  }
}
