import { listJobs } from "@/lib/store";
import StudioClient from "@/components/StudioClient";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const initialJobs = listJobs();
  return <StudioClient initialJobs={initialJobs} />;
}
