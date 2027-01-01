import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TubeForge — YouTube Automation Studio",
  description:
    "End-to-end faceless YouTube video automation studio: AI scripting, SEO, Gemini TTS, synced captions, FFmpeg assembly, thumbnails, and scheduled uploads.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-[#090b10] text-slate-100 antialiased">
        {children}
      </body>
    </html>
  );
}
