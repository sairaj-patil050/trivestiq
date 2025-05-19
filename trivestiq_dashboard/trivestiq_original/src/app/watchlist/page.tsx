// In src/app/watchlist/page.tsx
// @ts-nocheck
"use client";

import { useState, useEffect, useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { X, Plus, Search, Loader2, AlertCircle } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const formatCurrency = (value: number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(value);
const formatDate = (dateString: string) => new Date(dateString).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit' });

export default function WatchlistPage() {
    const [watchlist, setWatchlist] = useState<string[]>([]);
    const [liveData, setLiveData] = useState<any>({});
    const [selectedStock, setSelectedStock] = useState<string | null>(null);
    const [newSymbol, setNewSymbol] = useState('');
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    // Load watchlist from localStorage on initial render
    useEffect(() => {
        try {
            const savedWatchlist = localStorage.getItem('stockWatchlist');
            const initialWatchlist = savedWatchlist ? JSON.parse(savedWatchlist) : ["RELIANCE.NS", "TCS.NS", "INFY.NS"];
            setWatchlist(initialWatchlist);
            if (initialWatchlist.length > 0) {
                setSelectedStock(initialWatchlist[0]);
            }
        } catch (e) {
            console.error("Failed to parse watchlist from localStorage", e);
            setWatchlist(["RELIANCE.NS", "TCS.NS", "INFY.NS"]);
        }
    }, []);

    // Fetch data whenever the watchlist changes
    useEffect(() => {
        if (watchlist.length === 0) {
            setIsLoading(false);
            setLiveData({});
            return;
        }

        const fetchWatchlistData = async () => {
            setIsLoading(true);
            setError(null);
            try {
                const response = await fetch('http://localhost:5000/api/watchlist/data', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ symbols: watchlist }),
                });
                if (!response.ok) throw new Error("Failed to fetch data from server.");
                
                const data = await response.json();
                if (data.success) {
                    setLiveData(data.data);
                } else {
                    throw new Error(data.error);
                }
            } catch (err: any) {
                setError(err.message);
            } finally {
                setIsLoading(false);
            }
        };

        fetchWatchlistData();
    }, [watchlist]);

    // In src/app/watchlist/page.tsx

const handleAddStock = () => {
    // 1. Get the raw input from the user
    const rawInput = newSymbol.trim();
    if (!rawInput) return; // Do nothing if the input is empty

    // 2. Format the symbol correctly for yfinance
    const formattedSymbol = rawInput
        .toUpperCase()           // Convert to uppercase: "tata motors" -> "TATA MOTORS"
        .replace(/ /g, '')       // Remove all spaces: "TATA MOTORS" -> "TATAMOTORS"
        .replace(/\.NS$/, '')    // Remove .NS if user accidentally typed it
        + ".NS";                 // Add the required .NS suffix

    // 3. Add the clean, formatted symbol to the watchlist if it's not already there
    if (!watchlist.includes(formattedSymbol)) {
        const newWatchlist = [...watchlist, formattedSymbol];
        setWatchlist(newWatchlist);
        localStorage.setItem('stockWatchlist', JSON.stringify(newWatchlist));
        
        // Optionally, select the newly added stock
        setSelectedStock(formattedSymbol);
    }

    // 4. Clear the input field for the next entry
    setNewSymbol('');
};
 const handleRemoveStock = (symbolToRemove: string) => {
        const newWatchlist = watchlist.filter(symbol => symbol !== symbolToRemove);
        setWatchlist(newWatchlist);
        localStorage.setItem('stockWatchlist', JSON.stringify(newWatchlist));
        if (selectedStock === symbolToRemove) {
            setSelectedStock(newWatchlist.length > 0 ? newWatchlist[0] : null);
        }
    };
    const selectedStockData = useMemo(() => liveData[selectedStock], [liveData, selectedStock]);

    return (
    <div className="p-4 md:p-6 lg:p-8 bg-gray-900 text-white min-h-screen">
        <h1 className="text-3xl font-bold mb-6 text-white">My Watchlist</h1>
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left Column: Stock List and Add Form */}
            <div className="lg:col-span-1 space-y-4">
                <Card className="bg-gray-800/50 border-gray-700">
                    <CardHeader><CardTitle className="text-white">Add to Watchlist</CardTitle></CardHeader>
                    <CardContent>
                        <div className="flex gap-2">
                            <Input placeholder="e.g., MRF.NS" value={newSymbol} onChange={(e) => setNewSymbol(e.target.value)} onKeyPress={(e) => e.key === 'Enter' && handleAddStock()} className="bg-gray-700 border-gray-600 text-white placeholder-gray-400 focus:border-blue-500" />
                            <Button onClick={handleAddStock}><Plus className="h-4 w-4" /></Button>
                        </div>
                    </CardContent>
                </Card>

                <Card className="bg-gray-800/50 border-gray-700">
                    <CardContent className="p-2">
                        <div className="space-y-1">
                            {isLoading && <div className="p-4 text-center text-gray-400">Loading...</div>}
                            {error && <div className="p-4 text-center text-red-400">{error}</div>}
                            {!isLoading && watchlist.map(symbol => (
                                <div 
                                    key={symbol} 
                                    onClick={() => setSelectedStock(symbol)}
                                    className={`w-full text-left p-3 rounded-lg flex justify-between items-center transition-colors cursor-pointer ${selectedStock === symbol ? 'bg-blue-600/30' : 'hover:bg-gray-700/50'}`}
                                >
                                    <div>
                                        {/* --- FIX: Added text-white class --- */}
                                        <p className="font-bold text-white">{symbol.replace('.NS', '')}</p>
                                        <p className="text-xs text-gray-400">{liveData[symbol]?.name || 'Fetching...'}</p>
                                    </div>
                                    <div className="flex items-center gap-4">
                                        <div className="text-right">
                                            {/* --- FIX: Added text-white class --- */}
                                            <p className="font-medium text-white">{formatCurrency(liveData[symbol]?.price || 0)}</p>
                                            <p className={`text-xs ${liveData[symbol]?.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                                {liveData[symbol]?.change >= 0 ? '+' : ''}{liveData[symbol]?.change?.toFixed(2) || '0.00'}
                                            </p>
                                        </div>
                                        <Button variant="ghost" size="icon" className="hover:bg-red-500/20 rounded-full" onClick={(e) => {e.stopPropagation(); handleRemoveStock(symbol);}}>
                                            <X className="h-4 w-4 text-gray-400 hover:text-red-400" />
                                        </Button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Right Column: Chart and Details */}
            <div className="lg:col-span-2">
                <Card className="bg-gray-800/50 border-gray-700 min-h-[400px]">
                    {selectedStockData ? (
                        <>
                            <CardHeader>
                                {/* --- FIX: Added text-white and text-gray-400 classes --- */}
                                <CardTitle className="text-2xl text-white">{selectedStockData.name}</CardTitle>
                                <p className="text-gray-400">{selectedStockData.symbol}</p>
                            </CardHeader>
                            <CardContent>
                                <div className="h-80 -ml-4">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <LineChart data={selectedStockData.chart_data}>
                                            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                                            <XAxis dataKey="date" tickFormatter={formatDate} stroke="#9CA3AF" />
                                            <YAxis domain={['auto', 'auto']} stroke="#9CA3AF" tickFormatter={(val) => formatCurrency(val)} />
                                            <Tooltip contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #4B5563' }} />
                                            <Line type="monotone" dataKey="price" name="Price" stroke="#3B82F6" strokeWidth={2} dot={false} />
                                        </LineChart>
                                    </ResponsiveContainer>
                                </div>
                            </CardContent>
                        </>
                    ) : (
                        <div className="flex items-center justify-center h-full text-gray-500">
                            {isLoading ? <Loader2 className="h-8 w-8 animate-spin" /> : <p>Select a stock to view details</p>}
                        </div>
                    )}
                </Card>
            </div>
        </div>
    </div>
);
}