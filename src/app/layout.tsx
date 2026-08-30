import type { Metadata } from "next";
import "@rainbow-me/rainbowkit/styles.css";
import "@fontsource/archivo-narrow/600.css";
import "@fontsource/commissioner/400.css";
import "@fontsource/commissioner/700.css";
import "./globals.css";
import { Providers } from "@/app/providers";

export const metadata: Metadata = { title: "AdVerbatim | GenLayer", description: "Hear the contract in every cue." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body><Providers>{children}</Providers></body></html>; }
