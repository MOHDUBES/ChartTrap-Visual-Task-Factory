import fs from "node:fs";
import path from "node:path";
import type { ResultsPayload } from "@/types/charttrap";
import { ChartTrapClient } from "@/components/ChartTrapClient";

function loadResults(): ResultsPayload {
  const publicResults = path.join(process.cwd(), "public", "results.json");
  const raw = fs.readFileSync(publicResults, "utf-8");
  return JSON.parse(raw) as ResultsPayload;
}

export default function HomePage() {
  const results = loadResults();
  return <ChartTrapClient results={results} />;
}
