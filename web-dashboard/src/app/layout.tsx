import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "VirtualCampus AI — Dashboard",
  description: "Smart Virtual Classroom analytics and session launcher",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
