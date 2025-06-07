// @ts-nocheck
"use client";

import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, Brush } from 'recharts';
import { TrendingUp, BarChart3, Calendar, DollarSign, AlertCircle, Loader2, IndianRupee } from 'lucide-react';

// Placeholder for TopNav component
const TopNav: React.FC = () => {
  return (
    <nav className="bg-gray-800 p-4 text-white shadow-md">
      <div className="max-w-7xl mx-auto flex justify-between items-center">
        <h1 className="text-xl font-bold">TriVestIQ</h1>
      </div>
    </nav>
  );
};

// Interface definitions (unchanged)
interface DetailedPrediction {
  date: string;
  high: number;
  low: number;
  close: number;
}
interface PredictionResponse {
  success: boolean;
  stock_symbol: string;
  current_price: number;
  prediction_data: {
    date: string;
    actual: number | null;
    predicted: number | null;
  }[];
  predicted_values: DetailedPrediction[];
  summary: {
    predicted_high: number;
    predicted_low: number;
    expected_return_percent: number;
  };
  error?: string;
}

export default function PredictionPage() {
  const [stockSymbol, setStockSymbol] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [predictionData, setPredictionData] = useState<PredictionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Get the API URL from environment variables
  const apiUrl = process.env.NEXT_PUBLIC_API_URL;

  const handlePredict = async () => {
    if (!stockSymbol.trim()) return;
    
    setIsLoading(true);
    setError(null);
    setPredictionData(null);
    
    try {
      // Construct the URL using the environment variable and add a timestamp for cache busting
      const url = `${apiUrl}/api/prediction/predict?_=${new Date().getTime()}`;
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          stock_symbol: stockSymbol.trim(),
          days: 10
        }),
      });

      const data = await response.json();

      if (data.success) {
        setPredictionData(data);
      } else {
        setError(data.error || 'Failed to get predictions');
      }
    } catch (err) {
      setError('Failed to connect to prediction service. Make sure the backend is running on port 5000.');
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  const formatCurrency = (value: number | null | undefined) => {
    if (typeof value === 'number') {
      return `₹${value.toFixed(2)}`;
    }
    return 'N/A';
  };

  return (
    <div className="flex flex-col min-h-screen bg-gray-900 text-white">
      <TopNav /> 
      <main className="flex-grow p-4 md:p-6 lg:p-8">
        <div className="max-w-7xl mx-auto">
          {/* Input Section (unchanged) */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-white mb-2 flex items-center">
              <BarChart3 className="mr-3 h-8 w-8 text-blue-500" />
              Stock Price Prediction
            </h1>
            <p className="text-gray-400">
              Enter a stock symbol to get AI-powered price predictions for the next 10 days
            </p>
          </div>
          <Card className="bg-gray-800 border-gray-700 mb-8">
            <CardHeader>
              <CardTitle className="text-xl font-semibold text-white flex items-center">
                <TrendingUp className="mr-2 h-5 w-5 text-green-500" />
                Stock Symbol Input
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-col sm:flex-row gap-4">
                <div className="flex-grow">
                  <Label htmlFor="stock-symbol" className="text-gray-300 mb-2 block">
                    Stock Symbol
                  </Label>
                  <Input
                    id="stock-symbol"
                    type="text"
                    placeholder="e.g., RELIANCE.NS, TCS.NS"
                    value={stockSymbol}
                    onChange={(e) => setStockSymbol(e.target.value)}
                    className="bg-gray-700 border-gray-600 text-white placeholder-gray-400 focus:border-blue-500"
                    onKeyPress={(e) => e.key === 'Enter' && handlePredict()}
                    disabled={isLoading}
                  />
                </div>
                <div className="flex items-end">
                  <Button
                    onClick={handlePredict}
                    disabled={!stockSymbol.trim() || isLoading}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-2 h-10 w-full sm:w-auto"
                  >
                    {isLoading ? (<><Loader2 className="mr-2 h-4 w-4 animate-spin" />Predicting...</>) : ('Predict')}
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Results Area */}
          <div className="mt-8">
            {isLoading && (
              <Card className="bg-gray-800 border-gray-700">
                <CardContent className="p-12 flex flex-col items-center justify-center text-center">
                  <Loader2 className="h-12 w-12 animate-spin text-blue-500" />
                  <h3 className="mt-6 text-xl font-semibold text-white">Generating AI Prediction...</h3>
                  <p className="mt-2 text-gray-400">This may take a moment as the model trains on historical data.</p>
                </CardContent>
              </Card>
            )}

            {!isLoading && error && (
              <Card className="bg-red-900/20 border-red-700">
                <CardContent className="p-6">
                  <div className="flex items-center"><AlertCircle className="h-5 w-5 text-red-500 mr-3" />
                    <div>
                      <p className="font-bold text-red-300">Prediction Failed</p>
                      <p className="text-red-400">{error}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {!isLoading && predictionData && (
              <div className="space-y-8">
                {/* Chart Section */}
                <Card className="bg-gray-800 border-gray-700">
                  <CardHeader>
                    <CardTitle className="text-xl font-semibold text-white">Price Prediction Chart - {predictionData.stock_symbol}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="h-96">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={predictionData.prediction_data} margin={{ top: 5, right: 30, left: 10, bottom: 5 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                          <XAxis dataKey="date" stroke="#9CA3AF" tickFormatter={formatDate} />
                          <YAxis stroke="#9CA3AF" tickFormatter={(value) => formatCurrency(value)} domain={['auto', 'auto']} allowDataOverflow={true} />
                          <Tooltip 
                            contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '8px' }}
                            formatter={(value, name) => [formatCurrency(value), name.charAt(0).toUpperCase() + name.slice(1)]}
                            labelFormatter={(label) => `Date: ${formatDate(label)}`}
                          />
                          <Legend />
                          <Line type="monotone" dataKey="actual" name="Actual Price" stroke="#3B82F6" strokeWidth={2} dot={false} connectNulls={true} />
                          <Line type="monotone" dataKey="predicted" name="Predicted Price" stroke="#F87171" strokeDasharray="5 5" strokeWidth={2} dot={false} connectNulls={true} />
                          <Brush dataKey="date" height={30} stroke="#3B82F6" fill="rgba(59, 130, 246, 0.1)" tickFormatter={formatDate}>
                            <LineChart><Line dataKey="actual" stroke="#3B82F6" dot={false} /></LineChart>
                          </Brush>
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                {/* --- Corrected Predicted Values Table --- */}
                <Card className="bg-gray-800 border-gray-700">
                  <CardHeader>
                    <CardTitle className="text-xl font-semibold text-white flex items-center">
                        <Calendar className="mr-2 h-5 w-5 text-green-500" />
                        10-Day Price Predictions
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm text-left">
                        <thead>
                          <tr className="border-b border-gray-700">
                            <th className="py-3 px-4 font-medium text-gray-300">Date</th>
                            <th className="text-right py-3 px-4 font-medium text-gray-300">High</th>
                            <th className="text-right py-3 px-4 font-medium text-gray-300">Low</th>
                            <th className="text-right py-3 px-4 font-medium text-gray-300">Close</th>
                          </tr>
                        </thead>
                        <tbody>
                          {predictionData.predicted_values?.map((p) => (
                            <tr key={p.date} className="border-b border-gray-700/50">
                              <td className="py-3 px-4 text-gray-200">{formatDate(p.date)}</td>
                              <td className="text-right py-3 px-4 text-gray-200">{formatCurrency(p.high)}</td>
                              <td className="text-right py-3 px-4 text-gray-200">{formatCurrency(p.low)}</td>
                              <td className="text-right py-3 px-4 font-medium text-white">{formatCurrency(p.close)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>

                {/* --- Corrected Summary Statistics --- */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <Card className="bg-gray-800 border-gray-700">
                    <CardContent className="p-6 flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Predicted High</p>
                        <p className="text-2xl font-bold text-green-500">{formatCurrency(predictionData.summary.predicted_high)}</p>
                      </div>
                      <TrendingUp className="h-8 w-8 text-green-500" />
                    </CardContent>
                  </Card>
                  <Card className="bg-gray-800 border-gray-700">
                    <CardContent className="p-6 flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Predicted Low</p>
                        <p className="text-2xl font-bold text-red-500">{formatCurrency(predictionData.summary.predicted_low)}</p>
                      </div>
                      <TrendingUp className="h-8 w-8 text-red-500 transform rotate-180" />
                    </CardContent>
                  </Card>
                  <Card className="bg-gray-800 border-gray-700">
                    <CardContent className="p-6 flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Expected Return</p>
                        <p className={`text-2xl font-bold ${predictionData.summary.expected_return_percent >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                          {predictionData.summary.expected_return_percent >= 0 ? '+' : ''}{predictionData.summary.expected_return_percent.toFixed(2)}%
                        </p>
                      </div>
                      <IndianRupee className="h-8 w-8 text-blue-500" />
                    </CardContent>
                  </Card>
                </div>

                <Card className="bg-gray-800 border-gray-700 border-l-4 border-l-yellow-500">
                  <CardContent className="p-6">
                    <p className="text-sm text-gray-300">
                      <strong>Disclaimer:</strong> These are AI-generated predictions and not financial advice.
                    </p>
                  </CardContent>
                </Card>
              </div>
            )}
            
            {!isLoading && !error && !predictionData && (
              <Card className="bg-gray-800 border-gray-700">
                <CardContent className="p-12 text-center">
                  <BarChart3 className="h-16 w-16 text-gray-600 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-white">Ready to Predict</h3>
                  <p className="text-gray-400">Enter a stock symbol to get started.</p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
