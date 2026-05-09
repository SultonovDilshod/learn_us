"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Test {
  id: string;
  title_i18n: Record<string, string>;
  kind: string;
  level: number;
  published: boolean;
}
interface List { results: Test[] }

export default function AdminTests({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Test[]>([]);
  useEffect(() => {
    api<List>("/tests/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-slate-500">
            <th className="py-1">Sarlavha</th>
            <th>Kind</th>
            <th>Level</th>
            <th>Pub.</th>
          </tr>
        </thead>
        <tbody>
          {items.map((t) => (
            <tr key={t.id} className="border-t border-slate-100 dark:border-slate-800">
              <td className="py-2">{pickI18n(t.title_i18n, locale)}</td>
              <td>{t.kind}</td>
              <td>{t.level}</td>
              <td>{t.published ? "✓" : "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
