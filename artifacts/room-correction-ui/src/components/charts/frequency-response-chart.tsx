import { useMemo } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

interface FrequencyResponseChartProps {
  freqs: number[];
  magnitudeDb: number[];
  smoothedDb: number[];
}

export function FrequencyResponseChart({
  freqs,
  magnitudeDb,
  smoothedDb,
}: FrequencyResponseChartProps) {
  const data = useMemo(() => {
    return freqs.map((freq, i) => ({
      freq,
      raw: magnitudeDb[i],
      smoothed: smoothedDb[i],
    }));
  }, [freqs, magnitudeDb, smoothedDb]);

  const formatFreq = (value: number) => {
    if (value >= 1000) return `${(value / 1000).toFixed(0)}k`;
    return value.toFixed(0);
  };

  return (
    <div className="w-full h-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.3} />
          <XAxis
            dataKey="freq"
            scale="log"
            domain={[20, 20000]}
            tickFormatter={formatFreq}
            stroke="hsl(var(--muted-foreground))"
            style={{ fontSize: '11px', fontFamily: 'var(--app-font-mono)' }}
            label={{ value: 'Frequency (Hz)', position: 'insideBottom', offset: -5, style: { fill: 'hsl(var(--muted-foreground))', fontSize: '11px' } }}
          />
          <YAxis
            stroke="hsl(var(--muted-foreground))"
            style={{ fontSize: '11px', fontFamily: 'var(--app-font-mono)' }}
            label={{ value: 'Magnitude (dB)', angle: -90, position: 'insideLeft', style: { fill: 'hsl(var(--muted-foreground))', fontSize: '11px' } }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: 'hsl(var(--popover))',
              border: '1px solid hsl(var(--border))',
              borderRadius: '4px',
              fontSize: '11px',
              fontFamily: 'var(--app-font-mono)',
            }}
            formatter={(value: number) => `${value.toFixed(2)} dB`}
            labelFormatter={(label) => `${formatFreq(Number(label))} Hz`}
          />
          <Legend
            wrapperStyle={{ fontSize: '11px', fontFamily: 'var(--app-font-mono)' }}
          />
          <Line
            type="monotone"
            dataKey="raw"
            stroke="hsl(var(--chart-3))"
            strokeWidth={1}
            dot={false}
            name="Raw"
            isAnimationActive={false}
          />
          <Line
            type="monotone"
            dataKey="smoothed"
            stroke="hsl(var(--chart-1))"
            strokeWidth={2}
            dot={false}
            name="Smoothed"
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
