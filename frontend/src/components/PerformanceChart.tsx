"use client"; // Required for Recharts components

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area } from 'recharts';

// Sample data - replace with actual data later
const sampleData = [
  { date: 'Apr 25', actual: 102.0, predicted: null },
  { date: 'Apr 26', actual: 102.5, predicted: null },
  { date: 'Apr 27', actual: 103.0, predicted: null },
  { date: 'Apr 28', actual: 102.8, predicted: null },
  { date: 'Apr 29', actual: 102.2, predicted: null },
  { date: 'Apr 30', actual: 101.5, predicted: null },
  { date: 'May 1', actual: 101.0, predicted: 101.0 }, // Point where prediction starts
  { date: 'May 2', actual: null, predicted: 103.5 },
  { date: 'May 3', actual: null, predicted: 104.0 },
  { date: 'May 4', actual: null, predicted: 105.0 },
  { date: 'May 5', actual: null, predicted: 105.5 },
  { date: 'May 6', actual: null, predicted: 106.5 },
  { date: 'May 7', actual: null, predicted: 107.0 },
  { date: 'May 8', actual: null, predicted: 107.5 },
  { date: 'May 9', actual: null, predicted: 108.0 },
];

export function PerformanceChart() {
  return (
    <ResponsiveContainer width="100%" height={320}> {/* Use h-80 equivalent */}
      <AreaChart
        data={sampleData}
        margin={{
          top: 5,
          right: 30,
          left: 0,
          bottom: 5,
        }}
      >
        <defs>
          <linearGradient id="colorActual" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#2563eb" stopOpacity={0.8}/>
            <stop offset="95%" stopColor="#2563eb" stopOpacity={0}/>
          </linearGradient>
          <linearGradient id="colorPredicted" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
            <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="#4b5563" /> {/* Darker grid */}
        <XAxis dataKey="date" stroke="#9ca3af" fontSize={12} />
        <YAxis stroke="#9ca3af" fontSize={12} domain={['dataMin - 2', 'dataMax + 2']} tickFormatter={(value) => `${value.toFixed(0)}`} />
        <Tooltip
          contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '4px' }} // Dark tooltip
          labelStyle={{ color: '#d1d5db' }}
          itemStyle={{ color: '#d1d5db' }}
        />
        <Legend wrapperStyle={{ fontSize: '14px', paddingTop: '10px' }} />
        <Area type="monotone" dataKey="actual" stroke="#2563eb" fillOpacity={1} fill="url(#colorActual)" name="Actual" dot={false} strokeWidth={2} />
        <Area type="monotone" dataKey="predicted" stroke="#8b5cf6" fillOpacity={1} fill="url(#colorPredicted)" name="Predicted" strokeDasharray="5 5" dot={false} strokeWidth={2} />
         {/* Add vertical line for 'Today' */}
         {/* Find the index for 'May 1' or current date */}
         {/* Recharts doesn't have a built-in vertical line marker easily placed between points, 
             often requires custom elements or ReferenceLine if data aligns perfectly. 
             We'll omit the exact vertical line for now, but mark the data point. */}
         {/* Example of marking a specific point if needed */}
         {/* <ReferenceDot x="May 1" y={101.0} r={5} fill="orange" stroke="none" /> */}
      </AreaChart>
    </ResponsiveContainer>
  );
}

