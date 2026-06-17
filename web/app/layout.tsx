import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ChillKaga — AI Detection & Plagiarism Platform",
  description: "AI detection, plagiarism checking, humanizer tools, and instructor submission management",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
