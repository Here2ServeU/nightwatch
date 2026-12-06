import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "NightWatch · Map room",
  description: "Your 24/7 AI security engineer for Kubernetes.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
