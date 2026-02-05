import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "../globals.css";
import Sidebar from "@/components/dashboard/Sidebar";
import Toolbar from "@/components/dashboard/Toolbar";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Syntra AI Workflow Builder",
  description: "An intuitive, AI-powered application for creating, managing, and deploying complex workflows with a visual, node-based canvas.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <div className="top-border"></div>
        <div className="flex flex-col h-screen bg-[#111217] text-gray-200 pt-2">
          <Toolbar />
          <div className="flex flex-1 overflow-hidden">
            <aside className="w-72 bg-[#111217] flex-shrink-0 p-4 border-r border-gray-800/60">
              <Sidebar />
            </aside>
            <main className="flex-1 overflow-y-auto bg-[#0C0D10]">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
