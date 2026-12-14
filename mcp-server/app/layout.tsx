import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Humanity Loop | Lend your AI assistant",
  description:
    "See how Humanity Loop is testing ways to put the AI assistant you already use to work on public problems.",
  robots: { index: true, follow: true },
  openGraph: {
    title: "Humanity Loop | Lend your AI assistant",
    description: "Try the one-time AI pilot or read about a public correction we verified.",
    type: "website",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0 }}>{children}</body>
    </html>
  );
}
