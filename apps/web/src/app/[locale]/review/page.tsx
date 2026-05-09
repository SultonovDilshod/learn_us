"use client";

import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Infocard {
  id: string;
  title_i18n: Record<string, string>;
  short_text_i18n: Record<string, string>;
}

interface Queue {
  cards: Infocard[];
}

export default function ReviewPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("review");
  const [cards, setCards] = useState<Infocard[]>([]);
  const [idx, setIdx] = useState(0);
  const [reveal, setReveal] = useState(false);

  useEffect(() => {
    api<Queue>("/learning/review/queue/").then((d) => setCards(d.cards || [])).catch(() => {});
  }, []);

  async function grade(g: number) {
    const card = cards[idx];
    if (!card) return;
    await api("/learning/review/grade/", { body: { infocard: card.id, grade: g } });
    setReveal(false);
    setIdx((i) => i + 1);
  }

  if (!cards.length) return <p>{t("empty")}</p>;
  if (idx >= cards.length) return <p>✅</p>;

  const card = cards[idx];
  return (
    <div className="mx-auto max-w-xl space-y-4">
      <div className="card text-center">
        <h2 className="font-display text-xl font-bold">{pickI18n(card.title_i18n, locale)}</h2>
        {reveal ? (
          <p className="mt-3 text-slate-700 dark:text-slate-200">
            {pickI18n(card.short_text_i18n, locale)}
          </p>
        ) : (
          <button className="btn-secondary mt-3" onClick={() => setReveal(true)}>
            {t("grade")}
          </button>
        )}
      </div>
      {reveal && (
        <div className="grid grid-cols-4 gap-2">
          <button className="btn-secondary" onClick={() => grade(1)}>{t("again")}</button>
          <button className="btn-secondary" onClick={() => grade(3)}>{t("hard")}</button>
          <button className="btn-secondary" onClick={() => grade(4)}>{t("good")}</button>
          <button className="btn-primary" onClick={() => grade(5)}>{t("easy")}</button>
        </div>
      )}
    </div>
  );
}
