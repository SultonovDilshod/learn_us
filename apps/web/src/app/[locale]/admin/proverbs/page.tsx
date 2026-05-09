"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Proverb {
  id: string;
  text_i18n: Record<string, string>;
}
interface List { results: Proverb[] }

export default function AdminProverbs({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Proverb[]>([]);
  useEffect(() => {
    api<List>("/content/proverbs/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <ul className="space-y-2">
      {items.map((p) => (
        <li key={p.id} className="card">«{pickI18n(p.text_i18n, locale)}»</li>
      ))}
    </ul>
  );
}
