import type { Metadata } from "next";
import "./globals.css";
import { AppProvider } from "@/components/AppContext";
import { RootFrame } from "@/components/RootFrame";

export const metadata: Metadata = {
  title: "FeaturePulse",
  description: "Know what your users actually use."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <AppProvider>
          <RootFrame>{children}</RootFrame>
        </AppProvider>
      </body>
    </html>
  );
}
