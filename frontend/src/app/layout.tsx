import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar"; // Import the Sidebar component

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "TriVestIQ Dashboard",
  description: "Market analysis and stock prediction dashboard",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gray-800 text-gray-100`}>
        <div className="flex">
          <Sidebar />
          <main className="flex-grow p-4 md:p-8 md:ml-64"> {/* Adjusted padding and margin for responsiveness */}
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}

