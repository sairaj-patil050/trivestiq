"use client";

import { useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { motion } from 'framer-motion'; // Import motion
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

// Define the structure for a holding
interface Holding {
  symbol: string;
  name: string;
  shares: number;
  price: number;
  value: number;
  gainLoss: number;
  gainLossPercent: number;
}

// Sample Indian stock data (BSE/NSE)
const initialHoldingsData: Holding[] = [
  {
    symbol: "RELIANCE.NS",
    name: "Reliance Industries Ltd.",
    shares: 50,
    price: 2950.75,
    value: 147537.50,
    gainLoss: 15200.50,
    gainLossPercent: 11.5,
  },
  {
    symbol: "TCS.NS",
    name: "Tata Consultancy Services Ltd.",
    shares: 30,
    price: 3850.20,
    value: 115506.00,
    gainLoss: 8800.00,
    gainLossPercent: 8.2,
  },
  {
    symbol: "HDFCBANK.NS",
    name: "HDFC Bank Ltd.",
    shares: 100,
    price: 1480.50,
    value: 148050.00,
    gainLoss: -5100.75,
    gainLossPercent: -3.3,
  },
  {
    symbol: "INFY.NS",
    name: "Infosys Ltd.",
    shares: 75,
    price: 1510.00,
    value: 113250.00,
    gainLoss: 11250.00,
    gainLossPercent: 11.0,
  },
];

// Colors for Pie Chart
const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

// Animation variants for cards
const cardVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
};

export default function PortfolioPage() {
  const [holdingsData, setHoldingsData] = useState<Holding[]>(initialHoldingsData);
  const [symbol, setSymbol] = useState('');
  const [shares, setShares] = useState('');
  const [purchasePrice, setPurchasePrice] = useState('');

  const totalValue = holdingsData.reduce((sum, holding) => sum + holding.value, 0);
  const totalGainLoss = holdingsData.reduce((sum, holding) => sum + holding.gainLoss, 0);
  const initialInvestment = totalValue - totalGainLoss;
  const totalGainLossPercent = initialInvestment !== 0 ? (totalGainLoss / initialInvestment) * 100 : 0;
  const pieChartData = holdingsData.map(holding => ({ name: holding.symbol, value: holding.value }));

  const handleAddInvestment = (event: React.FormEvent) => {
    event.preventDefault();
    console.log("Adding Investment:", { symbol, shares, purchasePrice });
    // Add logic to update holdingsData state here in a real app
    setSymbol('');
    setShares('');
    setPurchasePrice('');
  };

  return (
    // Wrap the main container for staggered animations if needed, or individual components
    <motion.div 
      className="p-6 bg-gray-900 text-white min-h-screen space-y-6"
      initial="hidden"
      animate="visible"
      variants={{ visible: { transition: { staggerChildren: 0.1 } } }} // Stagger children animations
    >
      <motion.div 
        className="flex justify-between items-center mb-4"
        variants={cardVariants} // Apply variants to the header section
      >
        <h1 className="text-3xl font-bold">My Portfolio</h1>
        <Dialog>
          <DialogTrigger asChild>
            <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}> {/* Add hover/tap animation */}
              <Button>Add Investment</Button>
            </motion.div>
          </DialogTrigger>
          <DialogContent className="sm:max-w-[425px] bg-gray-800 border-gray-700 text-white">
            <DialogHeader>
              <DialogTitle>Add New Investment</DialogTitle>
              <DialogDescription>
                Enter the details of your new stock investment.
              </DialogDescription>
            </DialogHeader>
            <form onSubmit={handleAddInvestment}>
              <div className="grid gap-4 py-4">
                 {/* Form Inputs */}
                 <div className="grid grid-cols-4 items-center gap-4">
                  <Label htmlFor="symbol" className="text-right">
                    Symbol
                  </Label>
                  <Input
                    id="symbol"
                    value={symbol}
                    onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                    placeholder="e.g., RELIANCE.NS"
                    className="col-span-3 bg-gray-700 border-gray-600"
                    required
                  />
                </div>
                <div className="grid grid-cols-4 items-center gap-4">
                  <Label htmlFor="shares" className="text-right">
                    Shares
                  </Label>
                  <Input
                    id="shares"
                    type="number"
                    value={shares}
                    onChange={(e) => setShares(e.target.value)}
                    placeholder="e.g., 100"
                    className="col-span-3 bg-gray-700 border-gray-600"
                    required
                    min="1"
                  />
                </div>
                <div className="grid grid-cols-4 items-center gap-4">
                  <Label htmlFor="purchasePrice" className="text-right">
                    Purchase Price
                  </Label>
                  <Input
                    id="purchasePrice"
                    type="number"
                    value={purchasePrice}
                    onChange={(e) => setPurchasePrice(e.target.value)}
                    placeholder="e.g., 1500.50"
                    className="col-span-3 bg-gray-700 border-gray-600"
                    required
                    step="0.01"
                    min="0.01"
                  />
                </div>
              </div>
              <DialogFooter>
                <Button type="submit">Save Investment</Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Holdings Table Card - Animate this */}
        <motion.div 
          className="lg:col-span-2" 
          variants={cardVariants}
        >
          <Card className="bg-gradient-to-br from-gray-800 to-gray-900 border border-gray-700/50 text-white h-full shadow-lg"> {/* Enhanced card style */}
            <CardHeader>
              <CardTitle>Holdings</CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <Table className="min-w-full">
                <TableHeader>
                  <TableRow className="border-gray-700 hover:bg-gray-700/50">
                    <TableHead className="text-gray-400">Symbol</TableHead>
                    <TableHead className="text-right text-gray-400">Shares</TableHead>
                    <TableHead className="text-right text-gray-400">Price</TableHead>
                    <TableHead className="text-right text-gray-400">Value</TableHead>
                    <TableHead className="text-right text-gray-400">Gain/Loss</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {holdingsData.map((holding) => (
                    // Optional: Animate table rows as well
                    <motion.tr 
                      key={holding.symbol} 
                      className="border-gray-700 hover:bg-gray-700/50"
                      variants={cardVariants} // Reuse card variants or create specific row variants
                    >
                      <TableCell>
                        <div className="font-medium">{holding.symbol}</div>
                        <div className="text-xs text-gray-400">{holding.name}</div>
                      </TableCell>
                      <TableCell className="text-right">{holding.shares}</TableCell>
                      <TableCell className="text-right">₹{holding.price.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</TableCell>
                      <TableCell className="text-right">₹{holding.value.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</TableCell>
                      <TableCell className={`text-right font-semibold ${holding.gainLoss >= 0 ? "text-green-400" : "text-red-400"}`}>
                        <div>{holding.gainLoss >= 0 ? "+" : ""}₹{holding.gainLoss.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
                        <div className="text-xs">({holding.gainLossPercent.toFixed(2)}%)</div>
                      </TableCell>
                    </motion.tr>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </motion.div>

        {/* Portfolio Summary Card - Animate this */}
        <motion.div variants={cardVariants}>
          <Card className="bg-gradient-to-br from-gray-800 to-gray-900 border border-gray-700/50 text-white h-full shadow-lg"> {/* Enhanced card style */}
            <CardHeader>
              <CardTitle>Portfolio Summary</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6 flex flex-col justify-between h-[calc(100%-4rem)]"> {/* Adjust height calculation based on header */}
              <div>
                <div>
                  <p className="text-sm text-gray-400">Total Value</p>
                  <p className="text-2xl font-bold">₹{totalValue.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
                </div>
                <div className="mt-4">
                  <p className="text-sm text-gray-400">Total Gain/Loss</p>
                  <p className={`text-xl font-semibold ${totalGainLoss >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {totalGainLoss >= 0 ? '+' : ''}₹{totalGainLoss.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ({totalGainLossPercent.toFixed(2)}%)
                  </p>
                </div>
              </div>
              <div style={{ height: '250px' }} className="flex-grow"> {/* Allow chart to grow */}
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={pieChartData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                      nameKey="name"
                    >
                      {pieChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(value: number, name: string) => [`₹${value.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`, name]}
                      contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '4px' }} 
                      labelStyle={{ color: '#e5e7eb' }} 
                    />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </motion.div>
  );
}

