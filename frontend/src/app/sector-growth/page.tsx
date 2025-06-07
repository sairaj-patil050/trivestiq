// @ts-nocheck
// In src/app/sector-growth/page.tsx
"use client"; 

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Loader2, AlertCircle } from 'lucide-react';
import { Progress } from "@/components/ui/progress";

interface SectorData {
  name: string;
  change: number;
}

// Helper to determine recommendation (unchanged)
const getRecommendation = (change: number) => {
  if (change > 1) return { text: "Strong Buy", color: "text-green-400" };
  if (change > 0) return { text: "Buy", color: "text-green-400" };
  if (change > -1) return { text: "Hold", color: "text-yellow-400" };
  return { text: "Sell", color: "text-red-400" };
};

// --- CUSTOM TOOLTIP COMPONENT FOR THE CHART ---
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload; // The data for the hovered bar
    return (
      <div className="p-2 px-3 bg-gray-900/80 backdrop-blur-sm border border-gray-700 rounded-lg shadow-lg text-sm">
        <p className="font-bold text-white">{label}</p>
        <p className={`font-medium ${data.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
          Change: {`${data.change.toFixed(2)}%`}
        </p>
      </div>
    );
  }
  return null;
};
// --- END OF CUSTOM TOOLTIP ---


export default function SectorGrowthPage() {
    const [sectorData, setSectorData] = useState<SectorData[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchSectorData = async () => {
            try {
                const response = await fetch('http://localhost:5000/api/sector-growth/data');
                if (!response.ok) throw new Error("Network response failed.");
                
                const data = await response.json();
                if (data.success) {
                    setSectorData(data.data);
                } else {
                    throw new Error(data.error || "API returned an error.");
                }
            } catch (err: any) {
                setError(err.message);
            } finally {
                setIsLoading(false);
            }
        };

        fetchSectorData();
    }, []);

    if (isLoading) {
        return <div className="flex items-center justify-center h-screen bg-gray-900 text-white"><Loader2 className="h-10 w-10 animate-spin mr-3" /> Loading Sector Data...</div>;
    }
    if (error) {
        return <div className="flex items-center justify-center h-screen bg-gray-900 text-red-400"><AlertCircle className="h-10 w-10 mr-3" /> Failed to load data: {error}</div>;
    }

    const sortedChartData = [...sectorData].sort((a, b) => b.change - a.change);
    const breakdownData = [...sectorData].sort((a,b) => Math.abs(b.change) - Math.abs(a.change)).slice(0, 4);

    return (
        <div className="p-4 md:p-6 lg:p-8 bg-gray-900 text-white min-h-screen">
            <Card className="bg-gray-800/50 border-gray-700 mb-6">
                <CardHeader>
                    <CardTitle className="text-xl text-white">Sector Growth (24h)</CardTitle>
                </CardHeader>
                <CardContent>
                    <ResponsiveContainer width="100%" height={400}>
                        <BarChart data={sortedChartData} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                            <XAxis type="number" stroke="#A1A1AA" tickFormatter={(value) => `${value.toFixed(2)}%`} />
                            <YAxis type="category" dataKey="name" width={100} stroke="#A1A1AA" tickLine={false} axisLine={false} />
                            
                            {/* --- UPDATED TOOLTIP --- */}
                            <Tooltip
                              cursor={{ fill: 'rgba(128, 128, 128, 0.1)' }}
                              content={<CustomTooltip />} 
                            />
                            
                            <Bar dataKey="change" barSize={20}>
                                {sortedChartData.map((entry) => (
                                    <Cell key={`cell-${entry.name}`} fill={entry.change >= 0 ? '#22C55E' : '#EF4444'} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </CardContent>
            </Card>

            <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
                <Card className="bg-gray-800/50 border-gray-700">
                    <CardHeader><CardTitle className="text-xl text-white">Sector Breakdown</CardTitle></CardHeader>
                    <CardContent className="space-y-4 pt-2">
                        {breakdownData.map(sector => (
                            <div key={sector.name}>
                                <div className="flex justify-between items-center mb-1 text-sm">
                                    <span className="text-gray-300">{sector.name}</span>
                                    <span className={`font-medium ${sector.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                        {sector.change > 0 ? '+' : ''}{sector.change.toFixed(2)}%
                                    </span>
                                </div>
                                <Progress value={Math.abs(sector.change) * 25} className="h-1.5" indicatorClassName={sector.change >= 0 ? 'bg-green-500' : 'bg-red-500'} />
                            </div>
                        ))}
                    </CardContent>
                </Card>

                <Card className="bg-gray-800/50 border-gray-700">
                    <CardHeader><CardTitle className="text-xl text-white">Market Recommendations</CardTitle></CardHeader>
                    <CardContent className="space-y-3 pt-2">
                        {sortedChartData.slice(0, 5).map(sector => (
                            <div key={sector.name} className="flex justify-between items-center text-sm border-b border-gray-700/50 pb-2 last:border-b-0 last:pb-0">
                                <span className="text-gray-300">{sector.name}</span>
                                <div className="flex items-center gap-4">
                                  <span className={`font-semibold ${getRecommendation(sector.change).color}`}>{getRecommendation(sector.change).text}</span>
                                  <span className={`font-medium w-16 text-right ${sector.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                      {sector.change > 0 ? '+' : ''}{sector.change.toFixed(2)}%
                                  </span>
                                </div>
                            </div>
                        ))}
                    </CardContent>
                </Card>
            </div>
        </div>
    );
}