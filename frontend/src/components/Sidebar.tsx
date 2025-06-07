"use client";

import { useState } from "react";
import Link from "next/link";
import { LayoutDashboard, Newspaper, TrendingUp, Briefcase, Eye, Menu, X, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion"; // Import motion

const navItems = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "News", href: "/news", icon: Newspaper },
  { name: "Sector Growth", href: "/sector-growth", icon: TrendingUp },
  { name: "Portfolio", href: "/portfolio", icon: Briefcase },
  { name: "Prediction", href: "/prediction", icon: BarChart3 },
  { name: "Watchlist", href: "/watchlist", icon: Eye },
];

// Animation variants for nav items
const navItemVariants = {
  hover: { scale: 1.05, backgroundColor: "hsl(var(--sidebar-accent))" }, // Use sidebar accent color
  tap: { scale: 0.98 },
};

export function Sidebar() {
  const [isOpen, setIsOpen] = useState(false);
  const pathname = usePathname();

  return (
    <>
      {/* Mobile Menu Button */}
      <motion.div
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
      >
        <Button
          variant="ghost"
          size="icon"
          className="fixed top-4 left-4 z-50 md:hidden bg-gray-800 hover:bg-gray-700 text-white"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </Button>
      </motion.div>

      {/* Sidebar */}
      <aside
        className={`bg-gray-900 text-gray-200 flex flex-col h-screen fixed left-0 top-0 z-40 transition-transform duration-300 ease-in-out 
                  ${isOpen ? "translate-x-0" : "-translate-x-full"}
                  md:translate-x-0 md:w-64 md:p-4`}
        style={isOpen && typeof window !== "undefined" && window.innerWidth < 768 ? { width: "16rem", padding: "1rem" } : {}}
      >
        <div className={`${isOpen ? "block" : "hidden"} md:block w-full h-full flex flex-col`}>
          <div className="mb-8 flex justify-between items-center">
            <h1 className="text-2xl font-bold text-white">TriVestIQ</h1>
            <Button
              variant="ghost"
              size="icon"
              className="md:hidden text-white"
              onClick={() => setIsOpen(false)}
            >
              <X className="h-6 w-6" />
            </Button>
          </div>
          <nav className="flex-grow">
            <ul>
              {navItems.map((item) => (
                <motion.li
                  key={item.name}
                  className="mb-2"
                  variants={navItemVariants}
                  whileHover="hover"
                  whileTap="tap"
                >
                  <Link
                    href={item.href}
                    className={`flex items-center p-2 rounded transition-colors ${pathname === item.href ? "bg-blue-600 text-white" : "hover:bg-gray-700"}`}
                    onClick={() => setIsOpen(false)}
                  >
                    <item.icon className="mr-3 h-5 w-5 flex-shrink-0" />
                    <span className="flex-grow">{item.name}</span>
                  </Link>
                </motion.li>
              ))}
            </ul>
          </nav>
        </div>
      </aside>

      {/* Overlay */}
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 bg-black/60 z-30 md:hidden"
          onClick={() => setIsOpen(false)}
        ></motion.div>
      )}
    </>
  );
}

