"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { api, setTokens } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Option {
  slug: string;
  name_i18n: Record<string, string>;
}
interface OptionList { results: Option[] }

export default function RegisterPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("auth.register");
  const router = useRouter();
  const [workspaces, setWorkspaces] = useState<Option[]>([]);
  const [educations, setEducations] = useState<Option[]>([]);
  const [interests, setInterests] = useState<Option[]>([]);
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone: "",
    password: "",
    birth_date: "",
    gender: "male",
    workspace: "",
    education_level: "",
    interests: [] as string[],
    country: "Uzbekistan",
    region: "",
    consent: false,
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    Promise.all([
      api<OptionList>("/taxonomy/workspaces/").then((d) => setWorkspaces(d.results || [])).catch(() => {}),
      api<OptionList>("/taxonomy/education-levels/").then((d) => setEducations(d.results || [])).catch(() => {}),
      api<OptionList>("/taxonomy/interests/").then((d) => setInterests(d.results || [])).catch(() => {}),
    ]);
  }, []);

  function setField<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  function toggleInterest(slug: string) {
    setForm((f) => ({
      ...f,
      interests: f.interests.includes(slug)
        ? f.interests.filter((s) => s !== slug)
        : [...f.interests, slug],
    }));
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api<{ tokens: { access: string; refresh: string } }>("/auth/register", {
        body: {
          ...form,
          workspace: form.workspace || null,
          education_level: form.education_level || null,
        },
      });
      setTokens(res.tokens);
      router.push(`/${locale}/dashboard`);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="card mx-auto max-w-2xl space-y-3">
      <h1 className="font-display text-2xl font-bold">{t("title")}</h1>
      <div className="grid gap-3 md:grid-cols-2">
        <Field label={t("firstName")}>
          <input className="input" required value={form.first_name}
                 onChange={(e) => setField("first_name", e.target.value)} />
        </Field>
        <Field label={t("lastName")}>
          <input className="input" required value={form.last_name}
                 onChange={(e) => setField("last_name", e.target.value)} />
        </Field>
        <Field label={t("email")}>
          <input className="input" type="email" required value={form.email}
                 onChange={(e) => setField("email", e.target.value)} />
        </Field>
        <Field label={t("phone")}>
          <input className="input" value={form.phone}
                 onChange={(e) => setField("phone", e.target.value)} />
        </Field>
        <Field label={t("password")}>
          <input className="input" type="password" required value={form.password}
                 onChange={(e) => setField("password", e.target.value)} />
        </Field>
        <Field label={t("birthDate")}>
          <input className="input" type="date" required value={form.birth_date}
                 onChange={(e) => setField("birth_date", e.target.value)} />
        </Field>
        <Field label={t("gender")}>
          <select className="input" value={form.gender}
                  onChange={(e) => setField("gender", e.target.value)}>
            <option value="male">M</option>
            <option value="female">F</option>
            <option value="other">—</option>
          </select>
        </Field>
        <Field label={t("workspace")}>
          <select className="input" value={form.workspace}
                  onChange={(e) => setField("workspace", e.target.value)}>
            <option value="">—</option>
            {workspaces.map((w) => (
              <option key={w.slug} value={w.slug}>{pickI18n(w.name_i18n, locale)}</option>
            ))}
          </select>
        </Field>
        <Field label={t("education")}>
          <select className="input" value={form.education_level}
                  onChange={(e) => setField("education_level", e.target.value)}>
            <option value="">—</option>
            {educations.map((e) => (
              <option key={e.slug} value={e.slug}>{pickI18n(e.name_i18n, locale)}</option>
            ))}
          </select>
        </Field>
        <Field label={t("country")}>
          <input className="input" value={form.country}
                 onChange={(e) => setField("country", e.target.value)} />
        </Field>
        <Field label={t("region")}>
          <input className="input" value={form.region}
                 onChange={(e) => setField("region", e.target.value)} />
        </Field>
      </div>
      <div>
        <p className="mb-2 text-sm font-medium">{t("interests")}</p>
        <div className="flex flex-wrap gap-2">
          {interests.map((i) => {
            const active = form.interests.includes(i.slug);
            return (
              <button
                key={i.slug}
                type="button"
                onClick={() => toggleInterest(i.slug)}
                className={
                  "rounded-full border px-3 py-1 text-xs " +
                  (active
                    ? "border-brand-500 bg-brand-50 text-brand-700 dark:bg-brand-500/20"
                    : "border-slate-300 dark:border-slate-700")
                }
              >
                {pickI18n(i.name_i18n, locale)}
              </button>
            );
          })}
        </div>
      </div>
      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" checked={form.consent}
               onChange={(e) => setField("consent", e.target.checked)} />
        {t("consent")}
      </label>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button type="submit" className="btn-primary w-full" disabled={loading || !form.consent}>
        {t("submit")}
      </button>
    </form>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block">{label}</span>
      {children}
    </label>
  );
}
