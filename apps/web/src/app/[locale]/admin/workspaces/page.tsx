"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Workspace { slug: string; name_i18n: Record<string, string>; is_custom: boolean }
interface List { results: Workspace[] }

export default function AdminWorkspaces({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<Workspace[]>([]);
  const [form, setForm] = useState({ slug: "", uz: "", ru: "", en: "" });

  async function load() {
    const r = await api<List>("/taxonomy/workspaces/");
    setItems(r.results || []);
  }
  useEffect(() => {
    load();
  }, []);

  async function add(e: React.FormEvent) {
    e.preventDefault();
    await api("/taxonomy/workspaces/", {
      body: {
        slug: form.slug,
        name_i18n: { uz: form.uz, ru: form.ru, en: form.en },
        is_active: true,
      },
    });
    setForm({ slug: "", uz: "", ru: "", en: "" });
    load();
  }

  return (
    <div className="space-y-3">
      <form onSubmit={add} className="card grid gap-2 md:grid-cols-4">
        <input className="input" placeholder="slug" required value={form.slug}
               onChange={(e) => setForm({ ...form, slug: e.target.value })} />
        <input className="input" placeholder="uz" required value={form.uz}
               onChange={(e) => setForm({ ...form, uz: e.target.value })} />
        <input className="input" placeholder="ru" value={form.ru}
               onChange={(e) => setForm({ ...form, ru: e.target.value })} />
        <input className="input" placeholder="en" value={form.en}
               onChange={(e) => setForm({ ...form, en: e.target.value })} />
        <button type="submit" className="btn-primary md:col-span-4">Qo‘shish</button>
      </form>
      <ul className="grid gap-2 md:grid-cols-3">
        {items.map((w) => (
          <li key={w.slug} className="card">
            <p className="font-semibold">{pickI18n(w.name_i18n, locale)}</p>
            <p className="text-xs text-slate-500">{w.slug}{w.is_custom ? " · custom" : ""}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
