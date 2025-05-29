// @ts-nocheck
"use client";

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { TrendingUp, TrendingDown, DollarSign, Percent, Loader2, AlertCircle } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip as ChartTooltip, Legend, LineChart, Line, Tooltip, LabelList } from 'recharts';

// --- Reusable Helper Components ---
const formatCurrency = (value: number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(value);

const StatCard = ({ title, value, change, isPositive, icon }: any) => (
  <Card className="bg-gray-800/50 border-gray-700">
    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
      <CardTitle className="text-sm font-medium text-gray-400">{title}</CardTitle>
      {icon}
    </CardHeader>
    <CardContent>
      <div className="text-2xl font-bold text-white">{value}</div>
      <p className={`text-xs ${isPositive ? 'text-green-400' : 'text-red-400'}`}>{isPositive ? '+' : ''}{change}</p>
    </CardContent>
  </Card>
);

const WatchlistCard = ({ stock }: any) => {
    const isPositive = stock.change >= 0;
    const color = isPositive ? 'text-green-400' : 'text-red-400';
    const strokeColor = isPositive ? "#4ade80" : "#f87171";
    
    return (
        <Card className="bg-gray-800/50 border-gray-700 h-full flex flex-col hover:bg-gray-700/50 transition-colors duration-200">
            <CardContent className="p-4 flex-grow flex flex-col justify-between">
                <div>
                    <div className="flex justify-between items-start">
                        <div>
                            <p className="font-bold text-lg text-white">{stock.symbol.replace('.NS', '')}</p>
                            <p className="text-sm text-gray-400">{stock.name}</p>
                        </div>
                        <div className={`flex items-center text-sm font-medium ${color}`}>
                            {isPositive ? <TrendingUp className="h-4 w-4" /> : <TrendingDown className="h-4 w-4" />}
                            <span className="ml-1">{stock.change_percent.toFixed(2)}%</span>
                        </div>
                    </div>
                    <p className="text-2xl font-bold text-white mt-2">{formatCurrency(stock.price)}</p>
                </div>
                <div className="h-16 mt-2 -mb-4 -ml-4">
                    <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={stock.graph_data}><Line type="monotone" dataKey="price" stroke={strokeColor} strokeWidth={2} dot={false} /></LineChart>
                    </ResponsiveContainer>
                </div>
            </CardContent>
        </Card>
    );
};


// --- Main Dashboard Component ---
export default function DashboardPage() {
    const [liveData, setLiveData] = useState<any>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [lastUpdated, setLastUpdated] = useState<Date | null>(null); 
    
    // Get the API URL from environment variables
    const apiUrl = process.env.NEXT_PUBLIC_API_URL;

    useEffect(() => {
        const fetchDashboardData = async () => {
            try {
                // Construct the URL using the environment variable and add a timestamp for cache busting
                const url = `${apiUrl}/api/dashboard/data?_=${new Date().getTime()}`;
                const response = await fetch(url);
                if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
                const data = await response.json();
                if (data.success) { 
                    setLiveData(data);
                    setLastUpdated(new Date()); // Set the last updated time
                } 
                else { throw new Error(data.error || 'Failed to fetch dashboard data.'); }
            } catch (err: any) {
                setError(err.message);
                console.error("Dashboard fetch error:", err);
            } finally {
                if (isLoading) setIsLoading(false);
            }
        };

        fetchDashboardData();
        const interval = setInterval(fetchDashboardData, 60000); 
        return () => clearInterval(interval);
    }, [isLoading, apiUrl]);

    if (isLoading) {
        return <div className="flex items-center justify-center h-screen bg-gray-900 text-white"><Loader2 className="h-12 w-12 animate-spin text-blue-500" /><p className="ml-4 text-lg">Loading Live Dashboard...</p></div>;
    }
    if (error) {
        return <div className="flex items-center justify-center h-screen bg-gray-900 text-red-400 p-8"><AlertCircle className="h-12 w-12 mr-4" /><div><p className="font-bold text-lg">Failed to load dashboard data.</p><p className="text-sm">{error}</p></div></div>;
    }
    
    // --- DYNAMIC DATA CALCULATION ---
    // Assuming 10 shares per stock for portfolio calculation
    const portfolioValue = liveData?.watchlist_highlights.reduce((acc: number, stock: any) => acc + (stock.price * 10), 0) || 0;
    const dailyChangeValue = liveData?.watchlist_highlights.reduce((acc: number, stock: any) => acc + (stock.change * 10), 0) || 0;
    const dailyChangePercent = portfolioValue > 0 ? (dailyChangeValue / (portfolioValue - dailyChangeValue)) * 100 : 0;
    const watchlist = liveData?.watchlist_highlights || [];

    // Static data for now, can be made dynamic later
    const assetAllocationData = [{ name: 'Stocks', value: 85 }, { name: 'Bonds', value: 5 }, { name: 'Cash', value: 10 }];
    const COLORS = ['#3B82F6', '#8B5CF6', '#10B981'];
    const sectorPerformanceData = [ { name: 'Technology', value: 1.8 }, { name: 'Healthcare', value: -0.5 }, { name: 'Financial', value: 0.9 }, { name: 'Energy', value: 2.4 }];

    const CustomBarLabel = (props: any) => {
        const { x, y, width, height, value } = props;
        const isNegative = value < 0;
        const text = `${value.toFixed(1)}%`;

        // Determine position and styling based on bar width and value
        const textAnchor = Math.abs(width) < 40 ? "start" : "end"; 
        const xOffset = Math.abs(width) < 40 ? 5 : -5; 
        const fillColor = Math.abs(width) < 40 ? "#E2E8F0" : "white"; 

        const finalX = isNegative 
            ? (Math.abs(width) < 40 ? x + xOffset : x + xOffset) 
            : x + width + xOffset; 

        return (
            <text 
                x={finalX} 
                y={y + height / 2} 
                dy={4} 
                fill={fillColor} 
                fontSize={12} 
                textAnchor={textAnchor}
            >
                {text}
            </text>
        );
    };

    return (
        <>
            {/* Header and Last Updated Timestamp */}
            <div className="flex justify-between items-center mb-6">
                <h1 className="text-3xl font-bold text-white">Portfolio Summary</h1>
                {lastUpdated && (
                    <p className="text-sm text-gray-400">
                        Last Updated: {lastUpdated.toLocaleTimeString()}
                    </p>
                )}
            </div>
            
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6">
                <StatCard title="Total Value" value={formatCurrency(portfolioValue)} change={"Total Portfolio Worth"} isPositive={true} icon={<DollarSign className="h-4 w-4 text-gray-400" />} />
                <StatCard title="Daily Change" value={formatCurrency(dailyChangeValue)} change={`${dailyChangePercent.toFixed(2)}%`} isPositive={dailyChangeValue >= 0} icon={<TrendingUp className="h-4 w-4 text-gray-400" />} />
                <StatCard title="Total Return" value={formatCurrency(24819.67)} change={"+21.07%"} isPositive={true} icon={<Percent className="h-4 w-4 text-gray-400" />} />
                <Card className="bg-gray-800/50 border-gray-700"><CardHeader><CardTitle className="text-sm font-medium text-gray-400">Overall Trend</CardTitle></CardHeader><CardContent><div className="text-2xl font-bold text-green-400">Positive</div></CardContent></Card>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="lg:col-span-2 space-y-6">
                    <Card className="bg-gray-800/50 border-gray-700">
                        <CardHeader><CardTitle className="text-xl text-white">Watchlist Highlights</CardTitle></CardHeader>
                        <CardContent className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                            {watchlist.map((stock: any) => <WatchlistCard key={stock.symbol} stock={stock} />)}
                        </CardContent>
                    </Card>
                </div>
                <div className="space-y-6">
                    {/* --- ASSET ALLOCATION CARD --- */}
                    <Card className="bg-gray-800/50 border-gray-700">
                        <CardHeader><CardTitle className="text-xl text-white">Asset Allocation</CardTitle></CardHeader>
                        <CardContent className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Tooltip 
                                        formatter={(value: number, name: string) => [`${value.toFixed(1)}%`, name]} 
                                        cursor={{fill: 'rgba(100, 116, 139, 0.1)'}}
                                        contentStyle={{
                                            backgroundColor: '#1F2937', 
                                            border: '1px solid #374151',
                                            borderRadius: '8px'
                                        }}
                                        labelStyle={{ color: '#E2E8F0' }} 
                                        itemStyle={{ color: 'white' }}     
                                    />
                                    <Pie 
                                        data={assetAllocationData} 
                                        dataKey="value" 
                                        nameKey="name" 
                                        cx="50%" 
                                        cy="50%" 
                                        innerRadius={60} 
                                        outerRadius={80} 
                                        fill="#8884d8" 
                                        paddingAngle={5}
                                        labelLine={false} 
                                        label={({ name, percent }: {name: string, percent: number}) => `${(percent * 100).toFixed(0)}%`} 
                                    >
                                        {assetAllocationData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Legend iconType="circle" />
                                </PieChart>
                            </ResponsiveContainer>
                        </CardContent>
                    </Card>
                    {/* --- SECTOR PERFORMANCE CARD --- */}
                    <Card className="bg-gray-800/50 border-gray-700">
                        <CardHeader><CardTitle className="text-xl text-white">Sector Performance</CardTitle></CardHeader>
                        <CardContent>
                            <ResponsiveContainer width="100%" height={200}>
                                <BarChart 
                                    data={sectorPerformanceData} 
                                    layout="vertical" 
                                    margin={{ top: 5, right: 45, left: 10, bottom: 5 }}
                                >
                                    <XAxis type="number" hide />
                                    <YAxis 
                                        type="category" 
                                        dataKey="name" 
                                        width={80} 
                                        tick={{ fill: '#A1A1AA', fontSize: 12 }} 
                                        tickLine={false} 
                                        axisLine={false}
                                        interval={0} 
                                    />
                                    <ChartTooltip
                                        cursor={{fill: 'rgba(100, 116, 139, 0.1)'}}
                                        contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '8px' }}
                                        formatter={(value: number) => [`${value.toFixed(2)}%`, 'Change']}
                                        labelStyle={{ color: '#E2E8F0' }}
                                        itemStyle={{ color: 'white' }}
                                    />
                                    <Bar dataKey="value">
                                        {sectorPerformanceData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.value >= 0 ? '#22C55E' : '#EF4444'} />
                                        ))}
                                        <LabelList 
                                            dataKey="value" 
                                            content={<CustomBarLabel />} 
                                        />
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </CardContent>
                    </Card>
                </div>
            </div>
        </>
    );
}