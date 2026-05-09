"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Article {
  id: string;
  title_i18n: Record<string, string>;
  read_minutes: number;
  published: boolean;
}
interface List { results: Article[] }

export default function AdminArticles({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Article[]>([]);
  useEffect(() => {
    api<List>("/content/articles/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <ul className="grid gap-3 md:grid-cols-2">
      {items.map((a) => (
        <li key={a.id} className="card">
          <p className="font-semibold">{pickI18n(a.title_i18n, locale)}</p>
          <p className="text-xs text-slate-500">{a.read_minutes} min · {a.published ? "pub" : "draft"}</p>
        </li>
      ))}
    </ul>
  );
}
