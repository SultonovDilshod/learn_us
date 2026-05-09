import { setRequestLocale } from "next-intl/server";

export default function Terms({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  return (
    <article className="prose dark:prose-invert max-w-2xl">
      <h1>Foydalanish shartlari</h1>
      <p>Platformadan foydalanish orqali siz xizmat qoidalariga rozilik bildirasiz.</p>
    </article>
  );
}
