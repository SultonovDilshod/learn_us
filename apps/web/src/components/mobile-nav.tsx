"use client";

import { BookOpen, Home, RotateCw, Trophy, User } from "lucide-react";
import { useTranslations } from "next-intl";
import Link from "next/link";

export function MobileNav({ locale }: { locale: string }) {
  const t = useTranslations("nav");
  const items = [
    { href: `/${locale}/dashboard`, label: t("dashboard"), icon: Home },
    { href: `/${locale}/learn`, label: t("learn"), icon: BookOpen },
    { href: `/${locale}/review`, label: t("review"), icon: RotateCw },
    { href: `/${locale}/challenges`, label: t("challenges"), icon: Trophy },
    { href: `/${locale}/profile`, label: t("profile"), icon: User },
  ];
  return (
    <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-200 bg-white pb-2 pt-1 md:hidden dark:border-slate-800 dark:bg-slate-950">
      <ul className="flex justify-around text-xs">
        {items.map(({ href, label, icon: Icon }) => (
          <li key={href}>
            <Link href={href} className="flex flex-col items-center gap-1 px-2">
              <Icon size={20} />
              <span>{label}</span>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
