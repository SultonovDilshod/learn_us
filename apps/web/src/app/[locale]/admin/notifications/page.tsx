"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";

interface Notification {
  id: string;
  title_i18n: Record<string, string>;
  channels: string[];
  audience: Record<string, string | number>;
  sent_at: string | null;
  created_at: string;
}
interface List { results: Notification[] }

const CHANNELS = ["in_app", "email", "sms", "telegram"];

export default function AdminNotifications() {
  const [items, setItems] = useState<Notification[]>([]);
  const [form, setForm] = useState({
    title_uz: "",
    title_ru: "",
    title_en: "",
    body_uz: "",
    channels: ["in_app"] as string[],
    audience: { role: "" as string, workspace: "" as string, user_id: "" as string },
  });
  async function load() {
    const r = await api<List>("/notifications/admin/");
    setItems(r.results || []);
  }
  useEffect(() => {
    load();
  }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    const audience: Record<string, string> = {};
    if (form.audience.role) audience.role = form.audience.role;
    if (form.audience.workspace) audience.workspace = form.audience.workspace;
    if (form.audience.user_id) audience.user_id = form.audience.user_id;
    const created = await api<Notification>("/notifications/admin/", {
      body: {
        title_i18n: { uz: form.title_uz, ru: form.title_ru, en: form.title_en },
        body_i18n: { uz: form.body_uz },
        channels: form.channels,
        audience,
      },
    });
    await api(`/notifications/admin/${created.id}/send/`, { body: {} });
    load();
  }

  function toggleChannel(ch: string) {
    setForm((f) => ({
      ...f,
      channels: f.channels.includes(ch)
        ? f.channels.filter((c) => c !== ch)
        : [...f.channels, ch],
    }));
  }

  return (
    <div className="space-y-4">
      <form onSubmit={create} className="card grid gap-2 md:grid-cols-3">
        <input className="input" placeholder="Sarlavha (uz)" value={form.title_uz}
               onChange={(e) => setForm({ ...form, title_uz: e.target.value })} required />
        <input className="input" placeholder="Sarlavha (ru)" value={form.title_ru}
               onChange={(e) => setForm({ ...form, title_ru: e.target.value })} />
        <input className="input" placeholder="Sarlavha (en)" value={form.title_en}
               onChange={(e) => setForm({ ...form, title_en: e.target.value })} />
        <textarea className="input md:col-span-3" placeholder="Matn (uz)" value={form.body_uz}
               onChange={(e) => setForm({ ...form, body_uz: e.target.value })} required />
        <div className="md:col-span-3">
          <p className="mb-1 text-sm">Kanallar</p>
          <div className="flex gap-3 text-sm">
            {CHANNELS.map((c) => (
              <label key={c} className="flex items-center gap-1">
                <input type="checkbox" checked={form.channels.includes(c)} onChange={() => toggleChannel(c)} />
                {c}
              </label>
            ))}
          </div>
        </div>
        <input className="input" placeholder="Role (admin/user/...)" value={form.audience.role}
               onChange={(e) => setForm({ ...form, audience: { ...form.audience, role: e.target.value } })} />
        <input className="input" placeholder="Workspace slug" value={form.audience.workspace}
               onChange={(e) => setForm({ ...form, audience: { ...form.audience, workspace: e.target.value } })} />
        <input className="input" placeholder="User ID" value={form.audience.user_id}
               onChange={(e) => setForm({ ...form, audience: { ...form.audience, user_id: e.target.value } })} />
        <button className="btn-primary md:col-span-3" type="submit">Yaratish va yuborish</button>
      </form>
      <ul className="space-y-2">
        {items.map((n) => (
          <li key={n.id} className="card">
            <p className="font-semibold">{n.title_i18n.uz}</p>
            <p className="text-xs text-slate-500">
              {n.channels.join(", ")} · {n.sent_at ? `sent ${new Date(n.sent_at).toLocaleString()}` : "draft"}
            </p>
          </li>
        ))}
      </ul>
    </div>
  );
}
