"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Challenge {
  id: string;
  title_i18n: Record<string, string>;
  description_i18n: Record<string, string>;
  length_days: number;
  kind: string;
}
interface List { results: Challenge[] }

export default function ChallengesPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("challenges");
  const [items, setItems] = useState<Challenge[]>([]);
  useEffect(() => {
    api<List>("/challenges/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <div>
      <h1 className="mb-3 font-display text-2xl font-bold">{t("title")}</h1>
      <ul className="grid gap-3 md:grid-cols-2">
        {items.map((c) => (
          <li key={c.id} className="card">
            <h3 className="font-semibold">{pickI18n(c.title_i18n, locale)}</h3>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              {pickI18n(c.description_i18n, locale)}
            </p>
            <p className="mt-1 text-xs text-slate-500">{c.length_days} {t("day")}</p>
            <Link href={`/${locale}/challenges/${c.id}`} className="btn-primary mt-2 inline-flex">
              {t("join")}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
