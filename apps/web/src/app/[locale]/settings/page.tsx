"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { api, clearTokens } from "@/lib/api";

export default function SettingsPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("common.actions");
  const router = useRouter();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  async function changePassword(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    try {
      await api("/auth/change-password", {
        body: { current_password: current, new_password: next },
      });
      setMsg("✓");
    } catch (err) {
      setMsg((err as Error).message);
    }
  }

  function logout() {
    clearTokens();
    router.push(`/${locale}/login`);
  }

  return (
    <div className="mx-auto max-w-md space-y-4">
      <form onSubmit={changePassword} className="card space-y-2">
        <h2 className="font-display text-lg font-semibold">Parolni o‘zgartirish</h2>
        <input className="input" type="password" placeholder="Joriy parol"
               value={current} onChange={(e) => setCurrent(e.target.value)} />
        <input className="input" type="password" placeholder="Yangi parol"
               value={next} onChange={(e) => setNext(e.target.value)} />
        <button className="btn-primary w-full" type="submit">{t("save")}</button>
        {msg && <p className="text-sm">{msg}</p>}
      </form>
      <button className="btn-secondary w-full" onClick={logout}>
        {t("logout")}
      </button>
    </div>
  );
}
