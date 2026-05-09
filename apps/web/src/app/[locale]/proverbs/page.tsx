import { setRequestLocale } from "next-intl/server";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Proverb {
  id: string;
  text_i18n: Record<string, string>;
  meaning_i18n: Record<string, string>;
}
interface List { results: Proverb[] }

async function fetchProverbs(): Promise<Proverb[]> {
  try {
    return (await api<List>("/content/proverbs/", { cache: "no-store" })).results || [];
  } catch {
    return [];
  }
}

export default async function ProverbsPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const items = await fetchProverbs();
  if (!items.length) return <p className="text-slate-500">Maqollar hali yo‘q.</p>;
  return (
    <ul className="space-y-3">
      {items.map((p) => (
        <li key={p.id} className="card">
          <p className="font-display text-lg">«{pickI18n(p.text_i18n, locale)}»</p>
          <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">
            {pickI18n(p.meaning_i18n, locale)}
          </p>
        </li>
      ))}
    </ul>
  );
}
