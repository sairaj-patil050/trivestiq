"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ArrowUp, ArrowDown, TrendingUp, TrendingDown, Minus, DollarSign, Percent } from "lucide-react"; // Added more icons

interface PortfolioSummaryProps {
  totalValue: number;
  dailyChangeValue: number;
  dailyChangePercent: number;
  totalReturnValue: number;
  totalReturnPercent: number;
  trend: "Positive" | "Negative" | "Neutral";
}

// Sample data based on PDF - replace with actual data later
const summaryData: PortfolioSummaryProps = {
  totalValue: 142568.34,
  dailyChangeValue: 1245.89,
  dailyChangePercent: 0.88,
  totalReturnValue: 24819.67,
  totalReturnPercent: 21.07,
  trend: "Positive",
};

export function PortfolioSummary() {
  const { totalValue, dailyChangeValue, dailyChangePercent, totalReturnValue, totalReturnPercent, trend } = summaryData;

  const isPositiveChange = dailyChangeValue >= 0;
  const isPositiveReturn = totalReturnValue >= 0;

  let trendIcon, trendColor;
  switch (trend) {
    case "Positive":
      trendIcon = <TrendingUp className="h-5 w-5 text-green-500" />;
      trendColor = "text-green-500";
      break;
    case "Negative":
      trendIcon = <TrendingDown className="h-5 w-5 text-red-500" />;
      trendColor = "text-red-500";
      break;
    default:
      trendIcon = <Minus className="h-5 w-5 text-gray-500" />;
      trendColor = "text-gray-500";
      break;
  }

  const cardBaseClasses = "bg-gray-800 border border-gray-700 text-white shadow-md hover:shadow-lg hover:border-gray-600 transition-all duration-200 ease-in-out transform hover:-translate-y-1";

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <Card className={cardBaseClasses}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-400">Total Value</CardTitle>
          <DollarSign className="h-4 w-4 text-gray-500" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">₹{totalValue.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
          {/* Optional: Add small text like "Updated just now" */}
           <p className="text-xs text-gray-500 pt-1">Total portfolio worth</p>
        </CardContent>
      </Card>
      <Card className={cardBaseClasses}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-400">Daily Change</CardTitle>
          {isPositiveChange ? <ArrowUp className="h-4 w-4 text-green-500" /> : <ArrowDown className="h-4 w-4 text-red-500" />}
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${isPositiveChange ? "text-green-500" : "text-red-500"}`}>
            {isPositiveChange ? "+" : ""}₹{dailyChangeValue.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
          <p className={`text-xs ${isPositiveChange ? "text-green-500" : "text-red-500"}`}>
            {isPositiveChange ? "+" : ""}{dailyChangePercent.toFixed(2)}%
          </p>
        </CardContent>
      </Card>
      <Card className={cardBaseClasses}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-400">Total Return</CardTitle>
           {/* Using Percent icon for return */}
           <Percent className={`h-4 w-4 ${isPositiveReturn ? "text-green-500" : "text-red-500"}`} />
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${isPositiveReturn ? "text-green-500" : "text-red-500"}`}>
             {isPositiveReturn ? "+" : ""}₹{totalReturnValue.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </div>
           <p className={`text-xs ${isPositiveReturn ? "text-green-500" : "text-red-500"}`}>
             {isPositiveReturn ? "+" : ""}{totalReturnPercent.toFixed(2)}%
          </p>
        </CardContent>
      </Card>
      <Card className={cardBaseClasses}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-400">Overall Trend</CardTitle>
          {trendIcon}
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${trendColor}`}>{trend}</div>
          <p className="text-xs text-gray-500 pt-1">Based on recent performance</p>
        </CardContent>
      </Card>
    </div>
  );
}

