import type { Metadata } from "next";
import type { ReactNode } from "react";

import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "TeachMe — Smart Education & Memory Platform",
  description: "Multilingual education platform with infocards, mnemonic cards, spaced repetition, tests and challenges.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return children;
}
