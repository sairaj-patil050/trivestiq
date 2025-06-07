"use client";

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ResponsiveContainer, AreaChart, Area, Tooltip } from 'recharts'; // Changed LineChart to AreaChart, Line to Area

interface StockCardProps {
  ticker: string;
  companyName: string;
  price: number;
  changeValue: number;
  changePercent: number;
  chartData: { name: string; value: number }[];
}

// Custom Tooltip for the small chart
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-gray-900 bg-opacity-80 text-white p-1 rounded text-xs border border-gray-700">
        <p>{`Value: ${payload[0].value.toFixed(2)}`}</p>
      </div>
    );
  }
  return null;
};

const StockCard: React.FC<StockCardProps> = ({ ticker, companyName, price, changeValue, changePercent, chartData }) => {
  const isPositive = changeValue >= 0;
  const changeColor = isPositive ? 'text-green-500' : 'text-red-500';
  const chartColor = isPositive ? '#22c55e' : '#ef4444'; // green-500 or red-500
  const gradientId = `gradient-${ticker.replace(/[^a-zA-Z0-9]/g, '')}`; // Ensure valid ID

  return (
    <Card className="bg-gray-800 border border-gray-700 text-white shadow-md hover:shadow-lg hover:border-gray-600 transition-all duration-200 ease-in-out transform hover:-translate-y-1">
      <CardHeader className="flex flex-row items-start justify-between space-y-0 pb-2 pt-4 px-4">
        <div>
          <CardTitle className="text-base font-semibold">{ticker}</CardTitle>
          <p className="text-xs text-gray-400 truncate w-40">{companyName}</p>
        </div>
        <div className="text-right flex-shrink-0 ml-2">
          <p className="text-lg font-bold">₹{price.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
          <p className={`text-sm ${changeColor}`}>
            {isPositive ? '↑' : '↓'} {Math.abs(changeValue).toFixed(2)} ({changePercent.toFixed(2)}%)
          </p>
        </div>
      </CardHeader>
      <CardContent className="h-20 p-0">
        <ResponsiveContainer width="100%" height="100%">
          {/* Changed to AreaChart */}
          <AreaChart data={chartData} margin={{ top: 10, right: 0, bottom: 0, left: 0 }}>
             <defs>
                {/* Updated gradient ID and opacity */}
                <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={chartColor} stopOpacity={0.4}/>
                    <stop offset="95%" stopColor={chartColor} stopOpacity={0}/>
                </linearGradient>
            </defs>
            <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'rgba(156, 163, 175, 0.3)', strokeWidth: 1 }} />
            {/* Changed Line to Area, applied gradient fill, enabled animation */}
            <Area
              type="monotone"
              dataKey="value"
              stroke={chartColor}
              strokeWidth={2}
              fillOpacity={1} // Make fill visible
              fill={`url(#${gradientId})`} // Apply gradient fill
              dot={false}
              isAnimationActive={true} // Enable animation
            />
          </AreaChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

export default StockCard;

