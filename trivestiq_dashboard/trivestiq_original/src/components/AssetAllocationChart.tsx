"use client";

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const data = [
  { name: 'Stocks', value: 65 },
  { name: 'Bonds', value: 15 },
  { name: 'Cash', value: 12 },
  { name: 'Other', value: 8 },
];

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b']; // Blue, Purple, Green, Orange

// Custom Tooltip for Asset Allocation
const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-gray-900 bg-opacity-90 text-white p-2 rounded text-xs border border-gray-700 shadow-lg">
        <p className="font-semibold">{`${payload[0].name}: ${payload[0].value}%`}</p>
      </div>
    );
  }
  return null;
};

export function AssetAllocationChart() {
  return (
    <ResponsiveContainer width="100%" height={250}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          labelLine={false}
          outerRadius={85} // Slightly increased radius
          innerRadius={45} // Added inner radius for donut chart effect
          fill="#8884d8"
          dataKey="value"
          label={({ cx, cy, midAngle, innerRadius, outerRadius, percent, index }) => {
            const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
            // Position labels slightly outside if percentage is small
            const labelRadius = innerRadius + (outerRadius - innerRadius) * (percent < 0.05 ? 1.1 : 0.6);
            const x = cx + labelRadius * Math.cos(-midAngle * Math.PI / 180);
            const y = cy + labelRadius * Math.sin(-midAngle * Math.PI / 180);
            return (
              <text x={x} y={y} fill="white" textAnchor={x > cx ? 'start' : 'end'} dominantBaseline="central" fontSize={12} fontWeight="medium">
                {`${(percent * 100).toFixed(0)}%`}
              </text>
            );
          }}
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} stroke="#1f2937" strokeWidth={2} /> // Added stroke for separation
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(107, 114, 128, 0.1)' }} />
        <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '15px' }} iconSize={10} />
      </PieChart>
    </ResponsiveContainer>
  );
}

