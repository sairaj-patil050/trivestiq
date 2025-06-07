"use client";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const data = [
  { name: 'Technology', value: 1.2, market: 28.4 },
  { name: 'Healthcare', value: -0.8, market: 18.7 },
  { name: 'Financial', value: 0.5, market: 14.2 },
  { name: 'Consumer', value: -0.3, market: 12.6 },
  { name: 'Energy', value: 2.1, market: 8.5 },
  { name: 'Other', value: 0.2, market: 17.6 },
];

export function SectorPerformanceChart() {
  return (
    <ResponsiveContainer width="100%" height={250}>
      <BarChart
        data={data}
        layout="vertical"
        margin={{
          top: 5,
          right: 30,
          left: 20,
          bottom: 5,
        }}
      >
        <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#4b5563" />
        <XAxis type="number" stroke="#9ca3af" fontSize={12} tickFormatter={(value) => `${value}%`} />
        <YAxis dataKey="name" type="category" stroke="#9ca3af" fontSize={12} width={80} />
        <Tooltip
          contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '4px' }}
          labelStyle={{ color: '#d1d5db' }}
          itemStyle={{ color: '#d1d5db' }}
          formatter={(value: number, name: string) => {
            if (name === 'value') return [`${value > 0 ? '+' : ''}${value.toFixed(1)}%`, 'Change'];
            return null; // Don't show market value in tooltip by default, can be customized
          }}
          labelFormatter={(label) => `Sector: ${label}`}
        />
        {/* We can use a single Bar and color cells based on positive/negative value */}
        <Bar dataKey="value" name="Change" barSize={20}>
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.value >= 0 ? '#22c55e' : '#ef4444'} /> // Green for positive, Red for negative
          ))}
        </Bar>
        {/* If we wanted to show market share as well, we could add another Bar */}
        {/* <Bar dataKey="market" name="Market Share" fill="#3b82f6" /> */}
      </BarChart>
    </ResponsiveContainer>
  );
}

