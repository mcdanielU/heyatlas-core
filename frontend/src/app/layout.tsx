import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "HeyAtlas - AI Travel Concierge",
  description: "Plan your perfect trip with AI-powered itineraries and automated booking",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-white antialiased">{children}</body>
    </html>
  );
}
