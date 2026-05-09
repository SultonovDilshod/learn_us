import { setRequestLocale } from "next-intl/server";
import { useTranslations } from "next-intl";
import Link from "next/link";

import { api } from "@/lib/api";

interface LandingStats {
  users: number;
  infocards: number;
  mnemonics: number;
  articles: number;
  tests: number;
}

async function fetchStats(): Promise<LandingStats | null> {
  try {
    return await api<LandingStats>("/analytics/landing", { cache: "no-store" });
  } catch {
    return null;
  }
}

export default async function LandingPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const stats = await fetchStats();
  return <Landing stats={stats} locale={locale} />;
}

function Landing({ stats, locale }: { stats: LandingStats | null; locale: string }) {
  const t = useTranslations();
  const items: Array<[string, number | undefined]> = [
    ["landing.stats.users", stats?.users],
    ["landing.stats.infocards", stats?.infocards],
    ["landing.stats.articles", stats?.articles],
    ["landing.stats.tests", stats?.tests],
  ];
  const features: Array<[string, string]> = [
    ["landing.features.infocards", "landing.features.infocardsBody"],
    ["landing.features.spaced", "landing.features.spacedBody"],
    ["landing.features.challenges", "landing.features.challengesBody"],
    ["landing.features.levels", "landing.features.levelsBody"],
  ];
  return (
    <div className="space-y-12">
      <section className="space-y-4 text-center">
        <h1 className="font-display text-3xl font-bold md:text-5xl">
          {t("landing.hero.title")}
        </h1>
        <p className="mx-auto max-w-2xl text-slate-600 dark:text-slate-300">
          {t("landing.hero.subtitle")}
        </p>
        <div className="flex justify-center gap-3">
          <Link className="btn-primary" href={`/${locale}/register`}>
            {t("landing.hero.cta")}
          </Link>
          <Link className="btn-secondary" href={`/${locale}/about`}>
            {t("nav.about")}
          </Link>
        </div>
      </section>

      <section className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {items.map(([key, value]) => (
          <div key={key} className="card text-center">
            <div className="text-2xl font-bold text-brand-600">{value ?? "—"}</div>
            <div className="text-xs uppercase tracking-wide text-slate-500">
              {t(key as never)}
            </div>
          </div>
        ))}
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {features.map(([title, body]) => (
          <div key={title} className="card">
            <h3 className="mb-1 font-display text-lg font-semibold">
              {t(title as never)}
            </h3>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              {t(body as never)}
            </p>
          </div>
        ))}
      </section>
    </div>
  );
}
