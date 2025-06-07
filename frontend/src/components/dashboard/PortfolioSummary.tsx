import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress"; // Assuming Progress component exists for allocation bar
// Placeholder for a Donut Chart component - needs implementation or library
// import DonutChart from './DonutChart';

const PortfolioSummary = () => {
  // Placeholder data - replace with actual data later
  const totalValue = 142568.34;
  const dailyChangeValue = 1245.89;
  const dailyChangePercent = 0.88;
  const totalReturnValue = 24819.67;
  const totalReturnPercent = 21.07;
  const trend = "Positive";
  const assetAllocation = {
    stocks: 65,
    bonds: 20,
    cash: 15,
  };

  const isPositive = dailyChangeValue >= 0;
  const changeColor = isPositive ? 'text-green-500' : 'text-red-500';

  return (
    <Card className="bg-gray-800 border-gray-700 text-white">
      <CardHeader>
        <CardTitle className="text-lg font-semibold">Portfolio Summary</CardTitle>
        <p className="text-sm text-gray-400">Your investment overview</p>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-400">Total Value</p>
            <p className="text-2xl font-bold">₹{totalValue.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-400">Daily Change</p>
            <p className={`text-lg font-semibold ${changeColor}`}>
              {isPositive ? '↑' : '↓'} ₹{dailyChangeValue.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ({dailyChangePercent.toFixed(2)}%)
            </p>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
           <div>
             <p className="text-sm text-gray-400">Total Return</p>
             <p className="text-lg font-semibold text-green-500">
               ↑ ₹{totalReturnValue.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ({totalReturnPercent.toFixed(2)}%)
             </p>
           </div>
           <div className="text-right">
             <p className="text-sm text-gray-400">Trend</p>
             {/* Simple Trend indicator - enhance later */}
             <p className={`text-lg font-semibold ${trend === 'Positive' ? 'text-green-500' : 'text-red-500'}`}>{trend}</p>
           </div>
        </div>

        <div>
          <p className="text-sm font-medium mb-2">Asset Allocation</p>
          {/* Placeholder for Donut Chart - using simple bars for now */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span>Stocks</span>
              <span>{assetAllocation.stocks}%</span>
            </div>
            <Progress value={assetAllocation.stocks} className="h-2 bg-gray-700" indicatorClassName="bg-blue-500" />
            <div className="flex justify-between text-xs">
              <span>Bonds</span>
              <span>{assetAllocation.bonds}%</span>
            </div>
            <Progress value={assetAllocation.bonds} className="h-2 bg-gray-700" indicatorClassName="bg-purple-500" />
            <div className="flex justify-between text-xs">
              <span>Cash</span>
              <span>{assetAllocation.cash}%</span>
            </div>
            <Progress value={assetAllocation.cash} className="h-2 bg-gray-700" indicatorClassName="bg-yellow-500" />
          </div>
          {/* <DonutChart data={assetAllocation} /> */}
        </div>
      </CardContent>
    </Card>
  );
};

export default PortfolioSummary;

