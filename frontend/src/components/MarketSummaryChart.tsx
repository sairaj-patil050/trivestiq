"use client";

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

// Sample data for Indian indices - replace with actual data
const marketData = [
  { date: 'Apr 25', 'NIFTY 50': 22300, 'SENSEX': 73500, 'NIFTY BANK': 48200, 'NIFTY MIDCAP': 11000 },
  { date: 'Apr 26', 'NIFTY 50': 22350, 'SENSEX': 73600, 'NIFTY BANK': 48300, 'NIFTY MIDCAP': 11050 },
  { date: 'Apr 27', 'NIFTY 50': 22400, 'SENSEX': 73700, 'NIFTY BANK': 48400, 'NIFTY MIDCAP': 11100 },
  { date: 'Apr 28', 'NIFTY 50': 22380, 'SENSEX': 73650, 'NIFTY BANK': 48350, 'NIFTY MIDCAP': 11080 },
  { date: 'Apr 29', 'NIFTY 50': 22420, 'SENSEX': 73750, 'NIFTY BANK': 48450, 'NIFTY MIDCAP': 11120 },
  { date: 'Apr 30', 'NIFTY 50': 22450, 'SENSEX': 73800, 'NIFTY BANK': 48500, 'NIFTY MIDCAP': 11150 },
  { date: 'May 1', 'NIFTY 50': 22430, 'SENSEX': 73780, 'NIFTY BANK': 48480, 'NIFTY MIDCAP': 11130 },
  { date: 'May 2', 'NIFTY 50': 22480, 'SENSEX': 73850, 'NIFTY BANK': 48550, 'NIFTY MIDCAP': 11180 },
  { date: 'May 3', 'NIFTY 50': 22520, 'SENSEX': 73900, 'NIFTY BANK': 48600, 'NIFTY MIDCAP': 11220 },
  { date: 'May 4', 'NIFTY 50': 22500.50, 'SENSEX': 74000.80, 'NIFTY BANK': 48500.20, 'NIFTY MIDCAP': 11200.00 }, // Today's values
];

// Updated colors for Indian Indices
const indexColors = {
  'NIFTY 50': '#3b82f6', // Blue
  'SENSEX': '#8b5cf6', // Purple
  'NIFTY BANK': '#10b981', // Green
  'NIFTY MIDCAP': '#f59e0b', // Orange
};

// Custom Tooltip for Market Summary
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-gray-900 bg-opacity-90 text-white p-2 rounded text-xs border border-gray-700 shadow-lg">
        <p className="font-semibold mb-1">{label}</p>
        {payload.map((pld: any) => (
          <div key={pld.dataKey} style={{ color: pld.color }}>
            {pld.dataKey}: {pld.value.toLocaleString()}
          </div>
        ))}
      </div>
    );
  }
  return null;
};

interface MarketSummaryChartProps {
  indices: string[]; // Accept list of indices to display
}

export function MarketSummaryChart({ indices }: MarketSummaryChartProps) {
  return (
    <ResponsiveContainer width="100%" height={250}>
      <LineChart
        data={marketData}
        margin={{
          top: 5,
          right: 5,
          left: 5,
          bottom: 5,
        }}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="#4b5563" strokeOpacity={0.5} />
        <XAxis dataKey="date" stroke="#9ca3af" fontSize={12} tickLine={false} axisLine={false} />
        <YAxis stroke="#9ca3af" fontSize={12} domain={['auto', 'auto']} tickFormatter={(value) => value.toLocaleString()} tickLine={false} axisLine={false} width={50} />
        <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'rgba(156, 163, 175, 0.3)', strokeWidth: 1 }} />
        <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} iconSize={10} />
        {/* Render lines based on the indices prop */}
        {indices.map((name) => (
          <Line
            key={name}
            type="monotone"
            dataKey={name}
            // @ts-ignore - indexColors keys match indices array elements
            stroke={indexColors[name] || '#8884d8'} // Fallback color
            dot={false}
            strokeWidth={2}
            name={name}
            activeDot={{ r: 4, strokeWidth: 0 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}

