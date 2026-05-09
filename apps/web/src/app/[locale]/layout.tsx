import { NextIntlClientProvider } from "next-intl";
import { getMessages, setRequestLocale } from "next-intl/server";
import { notFound } from "next/navigation";
import type { ReactNode } from "react";

import { MobileNav } from "@/components/mobile-nav";
import { Providers } from "@/components/providers";
import { SiteHeader } from "@/components/site-header";
import { locales } from "@/i18n/config";

export function generateStaticParams() {
  return locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
  children,
  params: { locale },
}: {
  children: ReactNode;
  params: { locale: string };
}) {
  if (!locales.includes(locale as (typeof locales)[number])) notFound();
  setRequestLocale(locale);
  const messages = await getMessages();
  return (
    <html lang={locale} suppressHydrationWarning>
      <body className="min-h-screen pb-16 md:pb-0">
        <Providers>
          <NextIntlClientProvider locale={locale} messages={messages}>
            <SiteHeader locale={locale} />
            <main className="container py-6">{children}</main>
            <MobileNav locale={locale} />
          </NextIntlClientProvider>
        </Providers>
      </body>
    </html>
  );
}
