import { setRequestLocale } from "next-intl/server";

export default function Privacy({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  return (
    <article className="prose dark:prose-invert max-w-2xl">
      <h1>Maxfiylik siyosati</h1>
      <p>
        TeachMe foydalanuvchining shaxsiy ma'lumotlarini xavfsiz saqlaydi, faqat platformaning
        ishlashi uchun zarur bo‘lgan miqdorda ishlatadi va uchinchi shaxslarga bermaydi.
      </p>
      <p>Parollar Argon2 algoritmi bilan shifrlanadi. Sessiyalar JWT yordamida boshqariladi.</p>
    </article>
  );
}
