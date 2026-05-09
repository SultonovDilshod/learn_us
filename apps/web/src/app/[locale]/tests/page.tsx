"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Test {
  id: string;
  title_i18n: Record<string, string>;
  level: number;
  kind: string;
  time_limit_sec: number;
}
interface List { results: Test[] }

export default function TestsPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("tests");
  const [tests, setTests] = useState<Test[]>([]);
  useEffect(() => {
    api<List>("/tests/").then((d) => setTests(d.results || [])).catch(() => {});
  }, []);
  return (
    <div>
      <h1 className="mb-3 font-display text-2xl font-bold">{t("title")}</h1>
      <ul className="grid gap-3 md:grid-cols-2">
        {tests.map((test) => (
          <li key={test.id} className="card">
            <h3 className="font-semibold">{pickI18n(test.title_i18n, locale)}</h3>
            <p className="text-xs text-slate-500">L{test.level} · {test.kind}</p>
            <Link href={`/${locale}/tests/${test.id}`} className="btn-primary mt-2 inline-flex">
              {t("start")}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
