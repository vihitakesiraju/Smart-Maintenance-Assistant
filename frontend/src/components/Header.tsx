import React from 'react';
import { useMetrics } from '../hooks/useMetrics';
import './Header.css';

export const Header: React.FC = () => {
  const { metrics } = useMetrics();

  const statusText = metrics
    ? metrics.total_queries > 0
      ? `${metrics.total_queries} queries processed`
      : 'Ready'
    : 'Loading metrics...';

  return (
    <header className="header">
      <div className="header-content">
        <h1>🔧 Smart Maintenance Assistant</h1>
        <p className="subtitle">AI-Powered Crusher Unit Maintenance Support</p>
      </div>
      <div className="metrics-badge">
        <span>{statusText}</span>
      </div>
    </header>
  );
};

