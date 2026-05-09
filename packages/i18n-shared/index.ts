export const SUPPORTED_LOCALES = ["uz", "ru", "en"] as const;
export type Locale = (typeof SUPPORTED_LOCALES)[number];
export const DEFAULT_LOCALE: Locale = "uz";

export interface I18N {
  uz: string;
  ru?: string;
  en?: string;
}

export function pickI18n(value: I18N | null | undefined, locale: string): string {
  if (!value) return "";
  return (
    (value as Record<string, string>)[locale] ||
    value.uz ||
    Object.values(value).find(Boolean) ||
    ""
  );
}
