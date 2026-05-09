"use client";

import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { pickI18n } from "@/lib/utils";

interface ChallengeDay {
  id: string;
  day_index: number;
  title_i18n: Record<string, string>;
}
interface Challenge {
  id: string;
  title_i18n: Record<string, string>;
  length_days: number;
  days: ChallengeDay[];
}
interface UserChallenge {
  current_day: number;
  completed_days: number[];
  streak: number;
  progress_pct: number;
}

export default function ChallengeDetail({
  params: { locale, id },
}: {
  params: { locale: string; id: string };
}) {
  const t = useTranslations("challenges");
  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [uc, setUc] = useState<UserChallenge | null>(null);

  useEffect(() => {
    api<Challenge>(`/challenges/${id}/`).then(setChallenge).catch(() => {});
  }, [id]);

  async function join() {
    const r = await api<UserChallenge>(`/challenges/${id}/join/`, { body: {} });
    setUc(r);
  }
  async function complete(day: number) {
    const r = await api<UserChallenge>(`/challenges/${id}/complete-day/${day}/`, { body: {} });
    setUc(r);
  }

  if (!challenge) return <p>...</p>;

  const completed = new Set(uc?.completed_days || []);

  return (
    <div className="mx-auto max-w-2xl space-y-4">
      <h1 className="font-display text-2xl font-bold">{pickI18n(challenge.title_i18n, locale)}</h1>
      {!uc && (
        <button className="btn-primary" onClick={join}>
          {t("join")}
        </button>
      )}
      {uc && (
        <div className="card">
          <p>{t("streak")}: {uc.streak}🔥 · {uc.progress_pct}%</p>
          <div className="mt-2 h-2 w-full rounded-full bg-slate-200 dark:bg-slate-800">
            <div className="h-2 rounded-full bg-brand-500" style={{ width: `${uc.progress_pct}%` }} />
          </div>
        </div>
      )}
      <ul className="grid grid-cols-5 gap-2">
        {challenge.days.map((d) => {
          const done = completed.has(d.day_index);
          return (
            <li key={d.id}>
              <button
                disabled={!uc || done}
                onClick={() => complete(d.day_index)}
                className={
                  "h-16 w-full rounded-xl border text-sm " +
                  (done
                    ? "border-brand-500 bg-brand-50 text-brand-700 dark:bg-brand-500/20"
                    : "border-slate-300 dark:border-slate-700")
                }
              >
                {t("day")} {d.day_index}
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
