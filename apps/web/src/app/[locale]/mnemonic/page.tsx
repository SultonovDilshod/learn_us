"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface MnemonicCard {
  id: string;
  question_i18n: Record<string, string>;
  answer_i18n: Record<string, string>;
  mnemonic_i18n: Record<string, string>;
}
interface List { results: MnemonicCard[] }

export default function MnemonicPage({ params: { locale } }: { params: { locale: string } }) {
  const [cards, setCards] = useState<MnemonicCard[]>([]);
  const [idx, setIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);

  useEffect(() => {
    api<List>("/content/mnemonic-cards/").then((d) => setCards(d.results || [])).catch(() => {});
  }, []);

  if (!cards.length) return <p>—</p>;
  const card = cards[idx % cards.length];
  return (
    <div className="mx-auto max-w-xl space-y-3">
      <div className="card cursor-pointer text-center" onClick={() => setFlipped((f) => !f)}>
        {flipped ? (
          <>
            <p className="font-display text-xl">{pickI18n(card.answer_i18n, locale)}</p>
            <p className="mt-2 text-sm italic text-slate-600 dark:text-slate-300">
              {pickI18n(card.mnemonic_i18n, locale)}
            </p>
          </>
        ) : (
          <p className="font-display text-xl">{pickI18n(card.question_i18n, locale)}</p>
        )}
      </div>
      <div className="flex justify-between">
        <button className="btn-secondary" onClick={() => { setIdx((i) => i - 1); setFlipped(false); }}>
          ←
        </button>
        <button className="btn-primary" onClick={() => { setIdx((i) => i + 1); setFlipped(false); }}>
          →
        </button>
      </div>
    </div>
  );
}
