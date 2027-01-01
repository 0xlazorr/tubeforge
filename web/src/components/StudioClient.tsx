"use client";

import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Circle,
  Clapperboard,
  FileText,
  Image as ImageIcon,
  Loader2,
  Mic,
  Play,
  Plus,
  Save,
  Sparkles,
  Subtitles,
  Trash2,
  Upload,
  Video,
  XCircle,
} from "lucide-react";
import type {
  PipelineStage,
  PrivacyStatus,
  StageState,
  VideoFormat,
  VideoJob,
} from "@/types/job";

interface HealthStatus {
  gemini: boolean;
  pexels: boolean;
  youtube: boolean;
  ffmpeg: boolean;
  python: boolean;
}

const STAGES: { key: PipelineStage; label: string }[] = [
  { key: "script", label: "Script & SEO" },
  { key: "voice", label: "Voiceover" },
  { key: "captions", label: "Captions" },
  { key: "media", label: "B-Roll" },
  { key: "video", label: "Render MP4" },
  { key: "thumbnail", label: "Thumbnail" },
  { key: "upload", label: "YouTube" },
];

function StageIcon({ state }: { state: StageState }) {
  if (state === "done") {
    return <CheckCircle2 className="h-4 w-4 text-emerald-400" />;
  }
  if (state === "running") {
    return <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />;
  }
  if (state === "failed") {
    return <XCircle className="h-4 w-4 text-rose-400" />;
  }
  return <Circle className="h-4 w-4 text-slate-600" />;
}

export default function StudioClient({
  initialJobs,
}: {
  initialJobs: VideoJob[];
}) {
  const [jobs, setJobs] = useState<VideoJob[]>(initialJobs);
  const [selectedId, setSelectedId] = useState<string | null>(
    initialJobs[0]?.id ?? null
  );
  const [health, setHealth] = useState<HealthStatus | null>(null);

  // Create form state
  const [topic, setTopic] = useState("");
  const [niche, setNiche] = useState("AI & Tech");
  const [format, setFormat] = useState<VideoFormat>("long");
  const [tone, setTone] = useState("engaging documentary");
  const [voiceName, setVoiceName] = useState("Kore");
  const [privacy, setPrivacy] = useState<PrivacyStatus>("private");
  const [publishAt, setPublishAt] = useState("");

  // Action flags & banner feedback
  const [creating, setCreating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [runningStage, setRunningStage] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const selectedJob = jobs.find((j) => j.id === selectedId) ?? null;

  useEffect(() => {
    fetch("/api/health")
      .then((res) => res.json())
      .then((data: { integrations?: HealthStatus }) => {
        if (data.integrations) setHealth(data.integrations);
      })
      .catch(() => {});
  }, []);

  function updateLocalJob(updated: VideoJob) {
    setJobs((prev) => {
      const exists = prev.some((j) => j.id === updated.id);
      if (!exists) return [updated, ...prev];
      return prev.map((j) => (j.id === updated.id ? updated : j));
    });
  }

  async function handleCreateJob(e: React.FormEvent) {
    e.preventDefault();
    if (!topic.trim()) return;
    setCreating(true);
    setError(null);
    setNotice(null);

    try {
      const res = await fetch("/api/jobs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          topic,
          niche,
          format,
          tone,
          voiceName,
          privacy,
          publishAt: publishAt || null,
        }),
      });
      const data = (await res.json()) as { job?: VideoJob; error?: string };
      if (!res.ok || !data.job) {
        throw new Error(data.error || "Failed to create video job");
      }
      updateLocalJob(data.job);
      setSelectedId(data.job.id);
      setTopic("");
      setNotice(`Created "${data.job.seo.title}" with ${data.job.beats.length} scenes.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create job");
    } finally {
      setCreating(false);
    }
  }

  async function handleSaveJob() {
    if (!selectedJob) return;
    setSaving(true);
    setError(null);
    setNotice(null);

    try {
      const res = await fetch(`/api/jobs/${selectedJob.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(selectedJob),
      });
      const data = (await res.json()) as { job?: VideoJob; error?: string };
      if (!res.ok || !data.job) {
        throw new Error(data.error || "Failed to save edits");
      }
      updateLocalJob(data.job);
      setNotice("Saved script, beat sheet, and SEO metadata.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Save failed");
    } finally {
      setSaving(false);
    }
  }

  async function handleRunStage(stage: string, liveUpload = false) {
    if (!selectedJob) return;
    setRunningStage(stage);
    setError(null);
    setNotice(null);

    try {
      const res = await fetch(`/api/jobs/${selectedJob.id}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ stage, liveUpload }),
      });
      const data = (await res.json()) as {
        job?: VideoJob;
        error?: string;
        ok?: boolean;
      };
      if (data.job) updateLocalJob(data.job);
      if (!res.ok) {
        throw new Error(data.error || `Stage "${stage}" failed`);
      }
      setNotice(
        stage === "all"
          ? "Completed end-to-end pipeline run."
          : `Completed stage: ${stage}.`
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Pipeline execution failed");
    } finally {
      setRunningStage(null);
    }
  }

  async function handleDeleteJob(jobId: string) {
    setError(null);
    setNotice(null);
    const res = await fetch(`/api/jobs/${jobId}`, { method: "DELETE" });
    if (res.ok) {
      const remaining = jobs.filter((j) => j.id !== jobId);
      setJobs(remaining);
      if (selectedId === jobId) {
        setSelectedId(remaining[0]?.id ?? null);
      }
      setNotice("Deleted job.");
    }
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-4 py-6 sm:px-6 lg:px-8">
      {/* Header */}
      <header className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-rose-500 to-orange-500 shadow-lg shadow-rose-500/20">
            <Clapperboard className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white">
              TubeForge Studio
            </h1>
            <p className="text-xs text-slate-400">
              End-to-End Faceless YouTube Video &amp; Upload Automation
            </p>
          </div>
        </div>

        {/* Integration Readiness Pills */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          {[
            { label: "Gemini AI", ok: health?.gemini },
            { label: "Pexels B-Roll", ok: health?.pexels },
            { label: "FFmpeg", ok: health?.ffmpeg },
            { label: "YouTube API", ok: health?.youtube },
          ].map((item) => (
            <span
              key={item.label}
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 ${
                item.ok
                  ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300"
                  : "border-slate-700 bg-slate-900/80 text-slate-400"
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  item.ok ? "bg-emerald-400" : "bg-amber-400"
                }`}
              />
              {item.label}
            </span>
          ))}
        </div>
      </header>

      {notice && (
        <div className="mb-4 rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-4 py-2.5 text-sm text-emerald-200">
          {notice}
        </div>
      )}
      {error && (
        <div className="mb-4 rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-2.5 text-sm text-rose-200">
          {error}
        </div>
      )}

      <div className="grid flex-1 grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left Sidebar: New Video Form + Queue */}
        <aside className="space-y-6 lg:col-span-4">
          <form
            onSubmit={handleCreateJob}
            className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5 shadow-xl"
          >
            <div className="mb-4 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-rose-400" />
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                New Video Project
              </h2>
            </div>

            <div className="space-y-3">
              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Video Topic / Idea
                </label>
                <input
                  type="text"
                  required
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="e.g. 5 AI Workflows Saving Creators 10 Hours/Week"
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-rose-500 focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs text-slate-400">
                    Channel Niche
                  </label>
                  <input
                    type="text"
                    value={niche}
                    onChange={(e) => setNiche(e.target.value)}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-rose-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs text-slate-400">
                    Format
                  </label>
                  <select
                    value={format}
                    onChange={(e) => setFormat(e.target.value as VideoFormat)}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-rose-500 focus:outline-none"
                  >
                    <option value="long">16:9 Long-Form</option>
                    <option value="shorts">9:16 Shorts</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs text-slate-400">
                    Voice (Gemini TTS)
                  </label>
                  <select
                    value={voiceName}
                    onChange={(e) => setVoiceName(e.target.value)}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-rose-500 focus:outline-none"
                  >
                    <option value="Kore">Kore (Balanced)</option>
                    <option value="Charon">Charon (Deep)</option>
                    <option value="Puck">Puck (Energetic)</option>
                    <option value="Aoede">Aoede (Warm)</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-xs text-slate-400">
                    Upload Privacy
                  </label>
                  <select
                    value={privacy}
                    onChange={(e) =>
                      setPrivacy(e.target.value as PrivacyStatus)
                    }
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-rose-500 focus:outline-none"
                  >
                    <option value="private">Private</option>
                    <option value="unlisted">Unlisted</option>
                    <option value="public">Public</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Narrative Tone
                </label>
                <input
                  type="text"
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-rose-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Scheduled Publish (optional ISO UTC)
                </label>
                <input
                  type="text"
                  value={publishAt}
                  onChange={(e) => setPublishAt(e.target.value)}
                  placeholder="2027-02-01T15:00:00Z"
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-600 focus:border-rose-500 focus:outline-none"
                />
              </div>

              <button
                type="submit"
                disabled={creating}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-rose-500 to-orange-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:brightness-110 disabled:opacity-50"
              >
                {creating ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Plus className="h-4 w-4" />
                )}
                {creating ? "Generating Blueprint..." : "Generate Script & Job"}
              </button>
            </div>
          </form>

          {/* Job Queue */}
          <div className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-300">
              Production Queue ({jobs.length})
            </h2>
            {jobs.length === 0 ? (
              <p className="text-xs text-slate-500">
                No jobs yet. Generate a video blueprint above or run{" "}
                <code className="text-cyan-400">tubeforge create</code> in the
                CLI.
              </p>
            ) : (
              <div className="space-y-2">
                {jobs.map((job) => (
                  <button
                    key={job.id}
                    onClick={() => setSelectedId(job.id)}
                    className={`w-full rounded-xl border p-3 text-left transition ${
                      selectedId === job.id
                        ? "border-rose-500/70 bg-rose-500/10"
                        : "border-slate-800 bg-slate-950/60 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="line-clamp-1 text-sm font-medium text-white">
                        {job.seo.title || job.topic}
                      </p>
                      <span className="shrink-0 rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-300">
                        {job.format}
                      </span>
                    </div>
                    <div className="mt-1.5 flex items-center justify-between text-[11px] text-slate-400">
                      <span>{job.niche}</span>
                      <span className="capitalize text-cyan-400">
                        {job.status}
                      </span>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </aside>

        {/* Main Studio Workspace */}
        <main className="space-y-6 lg:col-span-8">
          {!selectedJob ? (
            <div className="flex h-full min-h-[420px] flex-col items-center justify-center rounded-2xl border border-dashed border-slate-800 bg-[#111520]/40 p-10 text-center">
              <Video className="mb-3 h-10 w-10 text-slate-600" />
              <h3 className="text-base font-semibold text-slate-200">
                Select or Create a Video Job
              </h3>
              <p className="mt-1 max-w-md text-sm text-slate-400">
                TubeForge generates retention-tuned scripts, voiceovers,
                subtitles, B-roll edits, thumbnails, and scheduled YouTube
                uploads from one unified workspace.
              </p>
            </div>
          ) : (
            <>
              {/* Pipeline Control Bar */}
              <section className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="rounded-md bg-rose-500/20 px-2 py-0.5 text-xs font-semibold uppercase text-rose-300">
                        {selectedJob.format === "shorts"
                          ? "9:16 Short"
                          : "16:9 Long-Form"}
                      </span>
                      <span className="text-xs text-slate-500">
                        ID: {selectedJob.id}
                      </span>
                    </div>
                    <h2 className="mt-1 text-lg font-bold text-white">
                      {selectedJob.seo.title}
                    </h2>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      onClick={handleSaveJob}
                      disabled={saving}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs font-medium text-slate-200 hover:bg-slate-800 disabled:opacity-50"
                    >
                      {saving ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Save className="h-3.5 w-3.5" />
                      )}
                      Save Edits
                    </button>
                    <button
                      onClick={() => handleRunStage("all", false)}
                      disabled={Boolean(runningStage)}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-cyan-500 px-3.5 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
                    >
                      {runningStage === "all" ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Play className="h-3.5 w-3.5" />
                      )}
                      Run Full Pipeline
                    </button>
                    <button
                      onClick={() => handleDeleteJob(selectedJob.id)}
                      className="inline-flex items-center gap-1 rounded-lg border border-rose-500/30 bg-rose-500/10 px-2.5 py-2 text-xs text-rose-300 hover:bg-rose-500/20"
                      title="Delete job"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>

                {/* Stage Stepper */}
                <div className="mt-5 grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-7">
                  {STAGES.map((st) => {
                    const state = selectedJob.stages[st.key] ?? "pending";
                    return (
                      <button
                        key={st.key}
                        onClick={() => handleRunStage(st.key, false)}
                        disabled={Boolean(runningStage)}
                        className="flex flex-col items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-950/70 p-2.5 text-center transition hover:border-cyan-500/50 disabled:opacity-50"
                      >
                        <StageIcon
                          state={runningStage === st.key ? "running" : state}
                        />
                        <span className="text-[11px] font-medium text-slate-200">
                          {st.label}
                        </span>
                      </button>
                    );
                  })}
                </div>
              </section>

              {/* SEO Metadata Editor */}
              <section className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5">
                <div className="mb-4 flex items-center gap-2">
                  <FileText className="h-4 w-4 text-cyan-400" />
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                    YouTube SEO &amp; Packaging
                  </h3>
                </div>

                <div className="space-y-3">
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <div>
                      <label className="mb-1 block text-xs text-slate-400">
                        Primary Title
                      </label>
                      <input
                        type="text"
                        value={selectedJob.seo.title}
                        onChange={(e) =>
                          updateLocalJob({
                            ...selectedJob,
                            seo: { ...selectedJob.seo, title: e.target.value },
                          })
                        }
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-cyan-500 focus:outline-none"
                      />
                    </div>
                    <div>
                      <label className="mb-1 block text-xs text-slate-400">
                        Thumbnail Headline (3-4 bold words)
                      </label>
                      <input
                        type="text"
                        value={selectedJob.seo.thumbnailHeadline}
                        onChange={(e) =>
                          updateLocalJob({
                            ...selectedJob,
                            seo: {
                              ...selectedJob.seo,
                              thumbnailHeadline: e.target.value,
                            },
                          })
                        }
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm font-semibold text-amber-300 focus:border-cyan-500 focus:outline-none"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="mb-1 block text-xs text-slate-400">
                      Description &amp; Chapters
                    </label>
                    <textarea
                      rows={4}
                      value={selectedJob.seo.description}
                      onChange={(e) =>
                        updateLocalJob({
                          ...selectedJob,
                          seo: {
                            ...selectedJob.seo,
                            description: e.target.value,
                          },
                        })
                      }
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-cyan-500 focus:outline-none"
                    />
                  </div>

                  <div>
                    <label className="mb-1 block text-xs text-slate-400">
                      Tags (comma separated)
                    </label>
                    <input
                      type="text"
                      value={selectedJob.seo.tags.join(", ")}
                      onChange={(e) =>
                        updateLocalJob({
                          ...selectedJob,
                          seo: {
                            ...selectedJob.seo,
                            tags: e.target.value
                              .split(",")
                              .map((t) => t.trim())
                              .filter(Boolean),
                          },
                        })
                      }
                      className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-cyan-500 focus:outline-none"
                    />
                  </div>
                </div>
              </section>

              {/* Scene Beats */}
              <section className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5">
                <div className="mb-4 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Mic className="h-4 w-4 text-rose-400" />
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                      Scene-by-Scene Script &amp; B-Roll Beats (
                      {selectedJob.beats.length})
                    </h3>
                  </div>
                </div>

                <div className="space-y-3">
                  {selectedJob.beats.map((beat, idx) => (
                    <div
                      key={beat.index}
                      className="rounded-xl border border-slate-800 bg-slate-950/70 p-4"
                    >
                      <div className="mb-2 flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-cyan-400">
                          Beat {beat.index}: {beat.heading}
                        </span>
                        <span className="text-[11px] text-slate-500">
                          {beat.durationSec
                            ? `${beat.durationSec.toFixed(1)}s actual`
                            : `~${beat.targetSeconds}s target`}
                        </span>
                      </div>
                      <textarea
                        rows={2}
                        value={beat.narration}
                        onChange={(e) => {
                          const nextBeats = selectedJob.beats.map((b, i) =>
                            i === idx ? { ...b, narration: e.target.value } : b
                          );
                          updateLocalJob({ ...selectedJob, beats: nextBeats });
                        }}
                        className="mb-2 w-full rounded-lg border border-slate-800 bg-slate-900 px-3 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
                      />
                      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                        <input
                          type="text"
                          value={beat.visualQuery}
                          onChange={(e) => {
                            const nextBeats = selectedJob.beats.map((b, i) =>
                              i === idx
                                ? { ...b, visualQuery: e.target.value }
                                : b
                            );
                            updateLocalJob({
                              ...selectedJob,
                              beats: nextBeats,
                            });
                          }}
                          placeholder="Visual / Pexels B-Roll query"
                          className="rounded-lg border border-slate-800 bg-slate-900 px-2.5 py-1.5 text-xs text-slate-300"
                        />
                        <input
                          type="text"
                          value={beat.voiceStyle}
                          onChange={(e) => {
                            const nextBeats = selectedJob.beats.map((b, i) =>
                              i === idx
                                ? { ...b, voiceStyle: e.target.value }
                                : b
                            );
                            updateLocalJob({
                              ...selectedJob,
                              beats: nextBeats,
                            });
                          }}
                          placeholder="Voice delivery style"
                          className="rounded-lg border border-slate-800 bg-slate-900 px-2.5 py-1.5 text-xs text-slate-300"
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              {/* Outputs & Logs */}
              <section className="rounded-2xl border border-slate-800 bg-[#111520]/90 p-5">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Subtitles className="h-4 w-4 text-emerald-400" />
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                      Generated Artifacts &amp; Pipeline Logs
                    </h3>
                  </div>
                  <button
                    onClick={() => handleRunStage("upload", true)}
                    disabled={Boolean(runningStage)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/40 bg-rose-500/15 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/25 disabled:opacity-50"
                  >
                    <Upload className="h-3.5 w-3.5" />
                    Publish Live to YouTube
                  </button>
                </div>

                <div className="mb-4 grid grid-cols-1 gap-2 text-xs sm:grid-cols-2">
                  {[
                    {
                      icon: Mic,
                      label: "Voiceover WAV",
                      val: selectedJob.outputs.voiceoverPath,
                    },
                    {
                      icon: Subtitles,
                      label: "Captions SRT",
                      val: selectedJob.outputs.srtPath,
                    },
                    {
                      icon: Video,
                      label: "Rendered MP4",
                      val: selectedJob.outputs.videoPath,
                    },
                    {
                      icon: ImageIcon,
                      label: "Thumbnail",
                      val: selectedJob.outputs.thumbnailPath,
                    },
                  ].map((out) => (
                    <div
                      key={out.label}
                      className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950/70 px-3 py-2"
                    >
                      <out.icon className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                      <span className="shrink-0 font-medium text-slate-300">
                        {out.label}:
                      </span>
                      <span className="truncate text-slate-500">
                        {out.val || "Not generated yet"}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="max-h-48 overflow-y-auto rounded-xl border border-slate-800 bg-black/70 p-3 font-mono text-[11px] leading-relaxed text-slate-300">
                  {selectedJob.logs.length === 0 ? (
                    <span className="text-slate-600">No logs yet.</span>
                  ) : (
                    selectedJob.logs.map((line, i) => (
                      <div key={i}>{line}</div>
                    ))
                  )}
                </div>
              </section>
            </>
          )}
        </main>
      </div>
    </div>
  );
}
