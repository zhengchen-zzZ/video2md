import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Video2MD",
  description: "Convert any video to structured Markdown",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        <nav className="border-b px-6 py-3 flex items-center justify-between">
          <a href="/" className="font-bold text-lg">Video2MD</a>
          <div className="flex gap-4">
            <a href="/documents" className="text-gray-600 hover:text-gray-900">Documents</a>
          </div>
        </nav>
        <main>{children}</main>
      </body>
    </html>
  );
}
