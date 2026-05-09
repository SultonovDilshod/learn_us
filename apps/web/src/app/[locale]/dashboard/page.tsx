"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { api, clearTokens } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Profile {
  first_name: string;
  last_name: string;
  xp_total: number;
  level: number;
  streak_days: number;
}

interface Me {
  email: string;
  profile?: Profile;
}

interface Infocard {
  id: string;
  title_i18n: Record<string, string>;
  short_text_i18n: Record<string, string>;
  level: number;
}

export default function DashboardPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations();
  const router = useRouter();
  const [me, setMe] = useState<Me | null>(null);
  const [feed, setFeed] = useState<Infocard[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const u = await api<Me>("/auth/me");
        setMe(u);
        const f = await api<Infocard[]>("/content/infocards/feed/");
        setFeed(f);
      } catch {
        clearTokens();
        router.push(`/${locale}/login`);
      } finally {
        setLoading(false);
      }
    })();
  }, [locale, router]);

  if (loading) return <p>...</p>;
  if (!me) return null;

  const name = me.profile?.first_name || me.email;
  const level = me.profile?.level ?? 1;
  const xp = me.profile?.xp_total ?? 0;
  const streak = me.profile?.streak_days ?? 0;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="font-display text-2xl font-bold">
          {t("dashboard.welcome")}, {name}
        </h1>
      </header>

      <section className="grid grid-cols-3 gap-3">
        <Stat label={t("dashboard.yourLevel")} value={`L${level}`} />
        <Stat label="XP" value={String(xp)} />
        <Stat label={t("dashboard.streak")} value={`${streak}🔥`} />
      </section>

      <section>
        <h2 className="mb-2 font-display text-lg font-semibold">{t("dashboard.recommended")}</h2>
        {feed.length === 0 ? (
          <p className="text-sm text-slate-500">{t("dashboard.nothing")}</p>
        ) : (
          <ul className="grid gap-3 md:grid-cols-2">
            {feed.slice(0, 6).map((c) => (
              <li key={c.id} className="card">
                <h3 className="font-semibold">{pickI18n(c.title_i18n, locale)}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-300">
                  {pickI18n(c.short_text_i18n, locale)}
                </p>
                <div className="mt-2 flex items-center justify-between text-xs">
                  <span className="rounded-full bg-brand-50 px-2 py-0.5 text-brand-700 dark:bg-brand-500/20">
                    L{c.level}
                  </span>
                  <Link className="text-brand-600" href={`/${locale}/learn/${c.id}`}>
                    →
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="card text-center">
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
    </div>
  );
}
