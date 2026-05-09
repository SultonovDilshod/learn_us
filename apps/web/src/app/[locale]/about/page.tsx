import { setRequestLocale } from "next-intl/server";

export default function AboutPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  return (
    <article className="prose dark:prose-invert max-w-2xl">
      <h1>TeachMe</h1>
      <p>
        TeachMe — davlat xavfsizlik organlari xodimlari, harbiylar, abituriyentlar va mustaqil
        izlanuvchilar uchun ixtisoslashtirilgan ko‘p tilli ta'lim platformasi.
      </p>
      <p>
        Platforma qisqa <strong>infocard</strong>, <strong>mnemonic</strong> kartalar,
        <strong> spaced repetition</strong>, testlar, <strong>10 ta daraja</strong> va
        <strong> challenge</strong> tizimini birlashtiradi.
      </p>
    </article>
  );
}
