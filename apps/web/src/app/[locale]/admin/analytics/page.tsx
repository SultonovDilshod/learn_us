"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";

interface Dashboard {
  by_role: Record<string, number>;
  by_workspace: Array<{ profile__workspace__slug: string | null; c: number }>;
  by_region: Array<{ profile__region: string | null; c: number }>;
  level_distribution: Array<{ profile__level: number; c: number }>;
  top_infocards: Array<{ id: string; title_i18n: Record<string, string>; learned_count: number }>;
}

export default function AdminAnalytics() {
  const [d, setD] = useState<Dashboard | null>(null);
  useEffect(() => {
    api<Dashboard>("/analytics/admin/dashboard").then(setD).catch(() => {});
  }, []);
  if (!d) return <p>...</p>;
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <Section title="Role bo‘yicha" entries={Object.entries(d.by_role)} />
      <Section
        title="Workspace bo‘yicha"
        entries={d.by_workspace.map((r) => [r.profile__workspace__slug || "—", r.c])}
      />
      <Section
        title="Viloyat bo‘yicha"
        entries={d.by_region.map((r) => [r.profile__region || "—", r.c])}
      />
      <Section
        title="Level taqsimoti"
        entries={d.level_distribution.map((r) => [`L${r.profile__level}`, r.c])}
      />
      <Section
        title="Top infocard"
        entries={d.top_infocards.map((c) => [
          c.title_i18n.uz || c.id,
          c.learned_count,
        ])}
      />
    </div>
  );
}

function Section({ title, entries }: { title: string; entries: [string, number][] }) {
  return (
    <div className="card">
      <h3 className="mb-2 font-display text-sm font-semibold uppercase tracking-wide text-slate-500">
        {title}
      </h3>
      <ul className="space-y-1 text-sm">
        {entries.map(([k, v]) => (
          <li key={String(k)} className="flex justify-between">
            <span>{String(k)}</span>
            <span className="font-mono">{v}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
