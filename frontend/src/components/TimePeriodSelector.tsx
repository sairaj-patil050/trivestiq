"use client";

import { useState } from 'react';

const periods = ["Week", "Month", "Year"];

export function TimePeriodSelector() {
  const [activePeriod, setActivePeriod] = useState("Week");

  return (
    <div className="mb-4 border-b border-gray-700">
      {periods.map((period) => (
        <button
          key={period}
          onClick={() => setActivePeriod(period)}
          className={`py-2 px-4 font-medium transition-colors ${ 
            activePeriod === period
              ? 'text-blue-400 border-b-2 border-blue-400'
              : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          {period}
        </button>
      ))}
    </div>
  );
}

