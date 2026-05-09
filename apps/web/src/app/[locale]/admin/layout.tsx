import { useTranslations } from "next-intl";
import { setRequestLocale } from "next-intl/server";
import Link from "next/link";
import type { ReactNode } from "react";

export default function AdminLayout({
  children,
  params: { locale },
}: {
  children: ReactNode;
  params: { locale: string };
}) {
  setRequestLocale(locale);
  return (
    <div className="grid gap-6 md:grid-cols-[220px_1fr]">
      <Sidebar locale={locale} />
      <div>{children}</div>
    </div>
  );
}

function Sidebar({ locale }: { locale: string }) {
  const t = useTranslations("admin");
  const items: Array<[string, string]> = [
    ["", t("dashboard")],
    ["users", t("users")],
    ["infocards", t("infocards")],
    ["mnemonics", t("mnemonics")],
    ["tests", t("tests")],
    ["challenges", t("challenges")],
    ["articles", t("articles")],
    ["proverbs", t("proverbs")],
    ["categories", t("categories")],
    ["workspaces", t("workspaces")],
    ["notifications", t("notifications")],
    ["analytics", t("analytics")],
  ];
  return (
    <aside className="card sticky top-20 hidden h-fit md:block">
      <ul className="space-y-1 text-sm">
        {items.map(([slug, label]) => (
          <li key={slug}>
            <Link href={`/${locale}/admin${slug ? `/${slug}` : ""}`} className="block rounded px-2 py-1 hover:bg-slate-100 dark:hover:bg-slate-800">
              {label}
            </Link>
          </li>
        ))}
      </ul>
    </aside>
  );
}
