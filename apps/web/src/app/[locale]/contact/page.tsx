import { setRequestLocale } from "next-intl/server";

export default function Contact({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  return (
    <article className="prose dark:prose-invert max-w-2xl">
      <h1>Aloqa</h1>
      <p>Email: <a href="mailto:hello@teachme.local">hello@teachme.local</a></p>
    </article>
  );
}
