import React from 'react';
import { useMetrics } from '../hooks/useMetrics';
import './MetricsPanel.css';

const getMetricStatus = (value: number, target: number, lowerIsBetter: boolean): 'good' | 'warning' | 'error' => {
  if (lowerIsBetter) {
    if (value <= target) return 'good';
    if (value <= target * 1.5) return 'warning';
    return 'error';
  } else {
    if (value >= target) return 'good';
    if (value >= target * 0.8) return 'warning';
    return 'error';
  }
};

export const MetricsPanel: React.FC = () => {
  const { metrics, isLoading } = useMetrics();

  if (isLoading || !metrics) {
    return (
      <div className="metrics-panel">
        <div className="metric-item">
          <span className="metric-label">Loading metrics...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="metrics-panel">
      <MetricItem
        label="Top-K Hit Rate"
        value={metrics.top_k_hit_rate}
        unit="%"
        target={85}
        lowerIsBetter={false}
      />
      <MetricItem
        label="Avg Latency"
        value={metrics.avg_latency}
        unit="s"
        target={1.5}
        lowerIsBetter={true}
      />
      <MetricItem
        label="MTTR Reduction"
        value={metrics.mttr_reduction}
        unit="%"
        target={20}
        lowerIsBetter={false}
      />
      <MetricItem
        label="Hallucination Rate"
        value={metrics.hallucination_rate}
        unit="%"
        target={3}
        lowerIsBetter={true}
      />
    </div>
  );
};

interface MetricItemProps {
  label: string;
  value: number;
  unit: string;
  target: number;
  lowerIsBetter: boolean;
}

const MetricItem: React.FC<MetricItemProps> = ({
  label,
  value,
  unit,
  target,
  lowerIsBetter,
}) => {
  const status = getMetricStatus(value, target, lowerIsBetter);

  return (
    <div className="metric-item">
      <span className="metric-label">{label}</span>
      <span className={`metric-value ${status}`}>
        {value.toFixed(2)}{unit}
      </span>
    </div>
  );
};

