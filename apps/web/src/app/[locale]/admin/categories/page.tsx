"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Category { id: number; slug: string; name_i18n: Record<string, string> }
interface List { results: Category[] }

export default function AdminCategories({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Category[]>([]);
  useEffect(() => {
    api<List>("/taxonomy/categories/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <ul className="grid gap-2 md:grid-cols-3">
      {items.map((c) => (
        <li key={c.slug} className="card">
          <p className="font-semibold">{pickI18n(c.name_i18n, locale)}</p>
          <p className="text-xs text-slate-500">{c.slug}</p>
        </li>
      ))}
    </ul>
  );
}
