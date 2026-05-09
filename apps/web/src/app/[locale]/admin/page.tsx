"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";

interface Dashboard {
  users_total: number;
  users_today: number;
  users_active_24h: number;
  infocards_published: number;
  mnemonics: number;
  articles_published: number;
  tests: number;
  challenge_participants: number;
  by_role: Record<string, number>;
  test_attempts_7d: number;
}

export default function AdminDashboard() {
  const [data, setData] = useState<Dashboard | null>(null);
  useEffect(() => {
    api<Dashboard>("/analytics/admin/dashboard").then(setData).catch(() => {});
  }, []);
  if (!data) return <p>...</p>;

  const cards: Array<[string, number]> = [
    ["Foydalanuvchilar", data.users_total],
    ["Bugun ro‘yxat", data.users_today],
    ["Faol (24h)", data.users_active_24h],
    ["Infocard", data.infocards_published],
    ["Mnemonic", data.mnemonics],
    ["Maqolalar", data.articles_published],
    ["Testlar", data.tests],
    ["Test urinishlari (7d)", data.test_attempts_7d],
    ["Challenge ishtirokchilari", data.challenge_participants],
  ];
  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
      {cards.map(([label, value]) => (
        <div key={label} className="card">
          <div className="text-sm text-slate-500">{label}</div>
          <div className="mt-1 text-2xl font-bold">{value}</div>
        </div>
      ))}
    </div>
  );
}
