"use client";

import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ResultsPayload } from "@/types/charttrap";

const SERIES_COLORS = ["#3b82f6", "#f59e0b", "#ef4444", "#10b981"];

const TOOLTIP_STYLE: React.CSSProperties = {
  backgroundColor: "var(--surface)",
  borderColor: "var(--border)",
  color: "var(--ink)",
  borderRadius: "12px",
  fontSize: "12px",
};

export function ResultsCharts({
  results,
  chartTypeRows,
  knobRows,
}: {
  results: ResultsPayload;
  chartTypeRows: Array<Record<string, string | number>>;
  knobRows: Array<Record<string, string | number>>;
}) {
  const models = results.meta.models;

  return (
    <>
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-3xl border border-border bg-surface p-6">
          <h3 className="text-base font-bold text-ink">Model Accuracy by Chart Type (%)</h3>
          <p className="mb-4 text-xs text-muted">Balanced across all 8 chart families</p>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartTypeRows} margin={{ top: 10, right: 12, left: -12, bottom: 28 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis
                  dataKey="name"
                  tick={{ fill: "var(--muted)", fontSize: 11 }}
                  angle={-24}
                  textAnchor="end"
                />
                <YAxis domain={[0, 100]} tick={{ fill: "var(--muted)", fontSize: 11 }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Legend wrapperStyle={{ fontSize: "12px" }} />
                {models.map((m, i) => (
                  <Bar
                    key={m}
                    dataKey={m}
                    fill={SERIES_COLORS[i % SERIES_COLORS.length]}
                    radius={[4, 4, 0, 0]}
                  />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-surface p-6">
          <h3 className="text-base font-bold text-ink">
            Difficulty Knob Impact (Delta pp: Active - Inactive)
          </h3>
          <p className="mb-4 text-xs text-muted">
            Negative bars reveal which visual traps degrade accuracy most
          </p>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={knobRows} margin={{ top: 10, right: 12, left: -12, bottom: 42 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis
                  dataKey="name"
                  tick={{ fill: "var(--muted)", fontSize: 10 }}
                  angle={-32}
                  textAnchor="end"
                />
                <YAxis tick={{ fill: "var(--muted)", fontSize: 11 }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
                <Legend wrapperStyle={{ fontSize: "12px" }} />
                {models.map((m, i) => (
                  <Bar
                    key={m}
                    dataKey={m}
                    fill={SERIES_COLORS[i % SERIES_COLORS.length]}
                    radius={[4, 4, 0, 0]}
                  />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="mt-8 rounded-3xl border border-border bg-surface p-6">
        <h3 className="text-base font-bold text-ink">Accuracy Heatmap: Model vs. Question Type</h3>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="py-2 pr-4 text-left">Model</th>
                {results.meta.question_types.map((qt) => (
                  <th key={qt} className="px-2 py-2 text-center">
                    {qt.replace(/_/g, " ")}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {models.map((m) => (
                <tr key={m}>
                  <td className="whitespace-nowrap py-2.5 pr-4 font-semibold text-ink">{m}</td>
                  {results.meta.question_types.map((qt) => {
                    const st = results.by_question_type[m]?.[qt];
                    const pct = st ? Math.round(st.accuracy * 100) : null;
                    const bgOpacity = pct !== null ? Math.max(0.12, pct / 100) : 0.05;
                    return (
                      <td key={qt} className="p-1 text-center">
                        <div
                          className="rounded-lg px-2 py-1.5 font-semibold"
                          style={{
                            backgroundColor:
                              pct !== null
                                ? `rgba(59, 130, 246, ${bgOpacity * 0.75})`
                                : "transparent",
                          }}
                          title={st ? `${st.correct}/${st.n}` : "No tasks"}
                        >
                          {pct !== null ? `${pct}%` : "-"}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}
