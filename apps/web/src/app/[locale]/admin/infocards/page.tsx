"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Infocard {
  id: string;
  title_i18n: Record<string, string>;
  level: number;
  difficulty: string;
  published: boolean;
  category: number;
}
interface Category { id: number; slug: string; name_i18n: Record<string, string> }

interface List<T> { results: T[] }

const EMPTY_FORM = {
  title_uz: "",
  title_ru: "",
  title_en: "",
  short_uz: "",
  short_ru: "",
  short_en: "",
  body_uz: "",
  category: 0,
  level: 1,
  difficulty: "easy",
};

export default function AdminInfocards({ params: { locale } }: { params: { locale: string } }) {
  const [cards, setCards] = useState<Infocard[]>([]);
  const [cats, setCats] = useState<Category[]>([]);
  const [form, setForm] = useState({ ...EMPTY_FORM });
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const [c, cat] = await Promise.all([
        api<List<Infocard>>("/content/infocards/"),
        api<List<Category>>("/taxonomy/categories/"),
      ]);
      setCards(c.results || []);
      setCats(cat.results || []);
      if (cat.results?.[0] && !form.category) {
        setForm((f) => ({ ...f, category: cat.results[0].id }));
      }
    } finally {
      setLoading(false);
    }
  }
  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function save(e: React.FormEvent) {
    e.preventDefault();
    await api("/content/infocards/", {
      body: {
        title_i18n: { uz: form.title_uz, ru: form.title_ru, en: form.title_en },
        short_text_i18n: { uz: form.short_uz, ru: form.short_ru, en: form.short_en },
        body_i18n: { uz: form.body_uz },
        category: form.category,
        level: form.level,
        difficulty: form.difficulty,
        published: true,
      },
    });
    setForm({ ...EMPTY_FORM, category: form.category });
    load();
  }

  async function remove(id: string) {
    if (!confirm("O‘chirilsinmi?")) return;
    await api(`/content/infocards/${id}/`, { method: "DELETE" });
    load();
  }

  if (loading) return <p>...</p>;
  return (
    <div className="space-y-4">
      <form onSubmit={save} className="card grid gap-2 md:grid-cols-3">
        <input className="input" placeholder="Sarlavha (uz)" value={form.title_uz}
               onChange={(e) => setForm({ ...form, title_uz: e.target.value })} required />
        <input className="input" placeholder="Заголовок (ru)" value={form.title_ru}
               onChange={(e) => setForm({ ...form, title_ru: e.target.value })} />
        <input className="input" placeholder="Title (en)" value={form.title_en}
               onChange={(e) => setForm({ ...form, title_en: e.target.value })} />
        <textarea className="input md:col-span-3" placeholder="Qisqa matn (uz)" value={form.short_uz}
               onChange={(e) => setForm({ ...form, short_uz: e.target.value })} required />
        <select className="input" value={form.category}
                onChange={(e) => setForm({ ...form, category: Number(e.target.value) })}>
          {cats.map((c) => (
            <option key={c.id} value={c.id}>{pickI18n(c.name_i18n, locale)}</option>
          ))}
        </select>
        <input className="input" type="number" min={1} max={10} value={form.level}
               onChange={(e) => setForm({ ...form, level: Number(e.target.value) })} />
        <select className="input" value={form.difficulty}
                onChange={(e) => setForm({ ...form, difficulty: e.target.value })}>
          <option value="easy">easy</option>
          <option value="medium">medium</option>
          <option value="hard">hard</option>
        </select>
        <button className="btn-primary md:col-span-3" type="submit">Qo‘shish</button>
      </form>

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-slate-500">
              <th className="py-1">Sarlavha</th>
              <th>Level</th>
              <th>Diff.</th>
              <th>Pub.</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {cards.map((c) => (
              <tr key={c.id} className="border-t border-slate-100 dark:border-slate-800">
                <td className="py-2">{pickI18n(c.title_i18n, locale)}</td>
                <td>{c.level}</td>
                <td>{c.difficulty}</td>
                <td>{c.published ? "✓" : "—"}</td>
                <td>
                  <button className="text-xs text-red-600" onClick={() => remove(c.id)}>O‘chirish</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
