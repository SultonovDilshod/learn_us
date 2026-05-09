"use client";

import { useTranslations } from "next-intl";
import { useEffect, useMemo, useRef, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface Choice {
  id: string;
  text_i18n: Record<string, string>;
}
interface Question {
  id: string;
  kind: string;
  prompt_i18n: Record<string, string>;
  points: number;
  choices: Choice[];
}
interface Test {
  id: string;
  title_i18n: Record<string, string>;
  time_limit_sec: number;
  questions: Question[];
}

export default function TestRunner({
  params: { locale, id },
}: {
  params: { locale: string; id: string };
}) {
  const t = useTranslations("tests");
  const [test, setTest] = useState<Test | null>(null);
  const [answers, setAnswers] = useState<Record<string, string | string[]>>({});
  const [result, setResult] = useState<{ score: number; correct_count: number; total_count: number } | null>(null);
  const startedRef = useRef<number>(Date.now());
  const [now, setNow] = useState(Date.now());

  useEffect(() => {
    api<Test>(`/tests/${id}/`).then(setTest).catch(() => setTest(null));
    const i = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(i);
  }, [id]);

  const elapsed = Math.floor((now - startedRef.current) / 1000);
  const timeLeft = useMemo(
    () => (test?.time_limit_sec ? Math.max(0, test.time_limit_sec - elapsed) : null),
    [test, elapsed],
  );

  if (!test) return <p>...</p>;

  function setAnswer(qid: string, value: string | string[]) {
    setAnswers((a) => ({ ...a, [qid]: value }));
  }

  async function submit() {
    const payload = Object.entries(answers).map(([question, answer]) => ({ question, answer }));
    const res = await api<{ score: number; correct_count: number; total_count: number }>(
      `/tests/${id}/submit/`,
      { body: { answers: payload, elapsed_sec: elapsed } },
    );
    setResult(res);
  }

  if (result) {
    return (
      <div className="card mx-auto max-w-md text-center">
        <h2 className="font-display text-2xl font-bold">{t("result")}</h2>
        <p className="mt-2 text-3xl font-bold text-brand-600">{result.score.toFixed(0)}%</p>
        <p className="text-sm text-slate-500">
          {result.correct_count} / {result.total_count}
        </p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl space-y-4">
      <header className="flex items-center justify-between">
        <h1 className="font-display text-xl font-bold">{pickI18n(test.title_i18n, locale)}</h1>
        {timeLeft !== null && (
          <span className="rounded-full bg-slate-100 px-3 py-1 text-sm dark:bg-slate-800">
            ⏱ {timeLeft}s
          </span>
        )}
      </header>
      {test.questions.map((q, i) => (
        <div key={q.id} className="card">
          <p className="mb-2 font-semibold">
            {i + 1}. {pickI18n(q.prompt_i18n, locale)}
          </p>
          <div className="space-y-1">
            {q.choices.map((c) => {
              const checked =
                q.kind === "multi"
                  ? Array.isArray(answers[q.id]) && (answers[q.id] as string[]).includes(c.id)
                  : answers[q.id] === c.id;
              return (
                <label key={c.id} className="flex items-center gap-2 text-sm">
                  <input
                    type={q.kind === "multi" ? "checkbox" : "radio"}
                    name={q.id}
                    checked={checked}
                    onChange={() => {
                      if (q.kind === "multi") {
                        const cur = (answers[q.id] as string[]) || [];
                        setAnswer(
                          q.id,
                          checked ? cur.filter((x) => x !== c.id) : [...cur, c.id],
                        );
                      } else {
                        setAnswer(q.id, c.id);
                      }
                    }}
                  />
                  {pickI18n(c.text_i18n, locale)}
                </label>
              );
            })}
          </div>
        </div>
      ))}
      <button className="btn-primary w-full" onClick={submit}>
        {t("result")}
      </button>
    </div>
  );
}
