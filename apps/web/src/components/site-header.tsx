"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";

import { LanguageSwitcher } from "./language-switcher";
import { ThemeToggle } from "./theme-toggle";

export function SiteHeader({ locale }: { locale: string }) {
  const t = useTranslations();
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/80 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
      <div className="container flex h-14 items-center justify-between">
        <Link href={`/${locale}`} className="font-display text-lg font-bold text-brand-600">
          {t("common.appName")}
        </Link>
        <nav className="hidden gap-4 text-sm md:flex">
          <Link href={`/${locale}/articles`}>{t("nav.articles")}</Link>
          <Link href={`/${locale}/proverbs`}>{t("nav.proverbs")}</Link>
          <Link href={`/${locale}/about`}>{t("nav.about")}</Link>
          <Link href={`/${locale}/dashboard`}>{t("nav.dashboard")}</Link>
        </nav>
        <div className="flex items-center gap-2">
          <LanguageSwitcher />
          <ThemeToggle />
          <Link className="btn-secondary" href={`/${locale}/login`}>
            {t("common.actions.login")}
          </Link>
          <Link className="btn-primary hidden md:inline-flex" href={`/${locale}/register`}>
            {t("common.actions.register")}
          </Link>
        </div>
      </div>
    </header>
  );
}
