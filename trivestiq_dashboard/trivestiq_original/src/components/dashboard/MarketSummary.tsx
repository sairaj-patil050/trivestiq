import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

// Placeholder data for Indian indices
const indices = [
  { name: 'NIFTY 50', value: '22,500.50', change: '+150.25 (0.67%)', positive: true },
  { name: 'SENSEX', value: '74,000.80', change: '+450.10 (0.61%)', positive: true },
  { name: 'NIFTY BANK', value: '48,500.15', change: '-120.40 (0.25%)', positive: false },
  { name: 'NIFTY MIDCAP 100', value: '51,000.90', change: '+300.55 (0.59%)', positive: true },
];

const MarketSummary = () => {
  return (
    <Card className="bg-gray-800 border-gray-700 text-white">
      <CardHeader>
        <CardTitle className="text-lg font-semibold">Market Summary</CardTitle>
        <p className="text-sm text-gray-400">Today's major indices</p>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {indices.map((index) => (
            <div key={index.name} className="flex justify-between items-center">
              <span className="font-medium">{index.name}</span>
              <div className="text-right">
                <p className="font-semibold">{index.value}</p>
                <p className={`text-xs ${index.positive ? 'text-green-500' : 'text-red-500'}`}>
                  {index.positive ? '↑' : '↓'} {index.change}
                </p>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
};

export default MarketSummary;

