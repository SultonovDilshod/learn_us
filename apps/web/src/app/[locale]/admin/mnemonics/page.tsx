"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface MnemonicCard {
  id: string;
  question_i18n: Record<string, string>;
  answer_i18n: Record<string, string>;
  level: number;
}
interface List { results: MnemonicCard[] }

export default function AdminMnemonics({ params: { locale } }: { params: { locale: string } }) {
  const [items, setItems] = useState<MnemonicCard[]>([]);
  useEffect(() => {
    api<List>("/content/mnemonic-cards/").then((d) => setItems(d.results || [])).catch(() => {});
  }, []);
  return (
    <ul className="grid gap-3 md:grid-cols-2">
      {items.map((m) => (
        <li key={m.id} className="card">
          <p className="font-semibold">{pickI18n(m.question_i18n, locale)}</p>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            → {pickI18n(m.answer_i18n, locale)}
          </p>
          <p className="text-xs text-slate-500">L{m.level}</p>
        </li>
      ))}
    </ul>
  );
}
