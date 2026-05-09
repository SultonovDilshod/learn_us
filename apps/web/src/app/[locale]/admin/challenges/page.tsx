"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Challenge {
  id: string;
  title_i18n: Record<string, string>;
  kind: string;
  length_days: number;
  published: boolean;
}
interface List { results: Challenge[] }

export default function AdminChallenges({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Challenge[]>([]);
  useEffect(() => {
    api<List>("/challenges/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-sm">
        <thead><tr className="text-left text-slate-500"><th>Sarlavha</th><th>Kind</th><th>Days</th><th>Pub.</th></tr></thead>
        <tbody>
          {items.map((c) => (
            <tr key={c.id} className="border-t border-slate-100 dark:border-slate-800">
              <td className="py-2">{pickI18n(c.title_i18n, locale)}</td>
              <td>{c.kind}</td>
              <td>{c.length_days}</td>
              <td>{c.published ? "✓" : "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
