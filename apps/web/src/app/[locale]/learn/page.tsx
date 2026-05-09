"use client";

import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Infocard {
  id: string;
  title_i18n: Record<string, string>;
  short_text_i18n: Record<string, string>;
  body_i18n: Record<string, string>;
  level: number;
}

export default function LearnPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations();
  const [cards, setCards] = useState<Infocard[]>([]);
  const [idx, setIdx] = useState(0);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<Infocard[]>("/content/infocards/feed/").then(setCards).catch(() => setCards([]));
  }, []);

  async function grade(state: "learned" | "later" | "hard" | "favorite") {
    if (idx >= cards.length) return;
    setBusy(true);
    try {
      await api("/learning/learned-cards/", { body: { infocard: cards[idx].id, state } });
    } finally {
      setBusy(false);
      setIdx((i) => i + 1);
    }
  }

  if (!cards.length) return <p>{t("learn.empty")}</p>;
  if (idx >= cards.length) return <p>{t("learn.graded")} ✅</p>;

  const card = cards[idx];
  return (
    <div className="mx-auto max-w-xl space-y-4">
      <div className="card">
        <h2 className="font-display text-xl font-bold">{pickI18n(card.title_i18n, locale)}</h2>
        <p className="mt-2 text-slate-700 dark:text-slate-200">
          {pickI18n(card.short_text_i18n, locale)}
        </p>
        {pickI18n(card.body_i18n, locale) && (
          <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">
            {pickI18n(card.body_i18n, locale)}
          </p>
        )}
      </div>
      <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
        <button className="btn-primary" disabled={busy} onClick={() => grade("learned")}>
          {t("common.actions.learned")}
        </button>
        <button className="btn-secondary" disabled={busy} onClick={() => grade("later")}>
          {t("common.actions.later")}
        </button>
        <button className="btn-secondary" disabled={busy} onClick={() => grade("hard")}>
          {t("common.actions.hard")}
        </button>
        <button className="btn-secondary" disabled={busy} onClick={() => grade("favorite")}>
          {t("common.actions.favorite")}
        </button>
      </div>
    </div>
  );
}
