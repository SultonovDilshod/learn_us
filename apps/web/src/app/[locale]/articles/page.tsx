import { setRequestLocale } from "next-intl/server";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Article {
  id: string;
  title_i18n: Record<string, string>;
  summary_i18n: Record<string, string>;
  read_minutes: number;
}

interface ArticleList {
  results: Article[];
}

async function fetchArticles(): Promise<Article[]> {
  try {
    const data = await api<ArticleList>("/content/articles/", { cache: "no-store" });
    return data.results || [];
  } catch {
    return [];
  }
}

export default async function ArticlesPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const articles = await fetchArticles();
  if (!articles.length) {
    return <p className="text-slate-500">Maqolalar hali yo‘q.</p>;
  }
  return (
    <ul className="grid gap-3 md:grid-cols-2">
      {articles.map((a) => (
        <li key={a.id} className="card">
          <h3 className="font-display text-lg font-semibold">{pickI18n(a.title_i18n, locale)}</h3>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            {pickI18n(a.summary_i18n, locale)}
          </p>
          <p className="mt-2 text-xs text-slate-500">{a.read_minutes} min</p>
        </li>
      ))}
    </ul>
  );
}
