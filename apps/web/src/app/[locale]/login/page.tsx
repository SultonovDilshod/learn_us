"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { api, setTokens } from "@/lib/api";

export default function LoginPage({ params: { locale } }: { params: { locale: string } }) {
  const t = useTranslations("auth.login");
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api<{ tokens: { access: string; refresh: string }; must_change_password: boolean }>(
        "/auth/login",
        { body: { email, password } },
      );
      setTokens(res.tokens);
      router.push(res.must_change_password ? `/${locale}/settings` : `/${locale}/dashboard`);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="card mx-auto max-w-md space-y-3">
      <h1 className="font-display text-2xl font-bold">{t("title")}</h1>
      <label className="block text-sm">
        {t("email")}
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="input mt-1"
        />
      </label>
      <label className="block text-sm">
        {t("password")}
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="input mt-1"
        />
      </label>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button type="submit" className="btn-primary w-full" disabled={loading}>
        {t("submit")}
      </button>
      <p className="text-center text-sm">
        {t("noAccount")} <a href={`/${locale}/register`} className="text-brand-600">{t("register")}</a>
      </p>
    </form>
  );
}
