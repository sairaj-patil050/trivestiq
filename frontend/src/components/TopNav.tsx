import React from 'react';
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import Link from 'next/link';

const TopNav = () => {
  return (
    <nav className="bg-gray-900 border-b border-gray-700 px-4 py-3 flex justify-between items-center">
      <div className="flex items-center space-x-4">
        {/* Placeholder for Logo */}
        <span className="text-xl font-bold text-white">TriVestIQ</span>
        {/* Navigation Links */}
        <div className="hidden md:flex items-center space-x-4">
          <Link href="/" passHref>
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Dashboard</Button>
          </Link>
          <Link href="#" passHref> {/* Placeholder Link */}
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Watchlist</Button>
          </Link>
           <Link href="/sector-growth" passHref>
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Sector Growth</Button>
          </Link>
          <Link href="/portfolio" passHref>
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Portfolio</Button>
          </Link>
          <Link href="/prediction" passHref>
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Prediction</Button>
          </Link>
          <Link href="#" passHref> {/* Placeholder Link */}
            <Button variant="ghost" className="text-gray-300 hover:bg-gray-700 hover:text-white">Company Chart</Button>
          </Link>
        </div>
      </div>

      {/* User Profile Avatar */}
      <div className="flex items-center space-x-4">
         {/* Add Search, Notifications later if needed */}
         <Avatar>
           <AvatarImage src="https://github.com/shadcn.png" alt="@shadcn" />
           <AvatarFallback>AJ</AvatarFallback> {/* Match StockVista PDF */}
         </Avatar>
      </div>

      {/* Mobile Menu Button - Add later if needed */}

    </nav>
  );
};

export default TopNav;

