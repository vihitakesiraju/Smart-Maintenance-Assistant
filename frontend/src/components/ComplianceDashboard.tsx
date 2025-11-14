import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import './Dashboard.css';

export const ComplianceDashboard: React.FC = () => {
  const { logout } = useAuth();

  const handleLogout = () => {
    logout();
  };

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <div className="dashboard-header-content">
          <button className="back-to-home-btn" onClick={handleLogout} title="Logout">
            ←
          </button>
          <div>
            <h1>🛡️ Compliance Assistant</h1>
            <p className="subtitle">Smarter machines. Safer operations.</p>
          </div>
        </div>
      </div>
      <div className="coming-soon-container">
        <div className="coming-soon-content">
          <div className="coming-soon-icon">🚧</div>
          <h2>Coming Soon</h2>
          <p>
            The Compliance Assistant is currently under development. This feature will help you:
          </p>
          <ul className="coming-soon-features">
            <li>Read and understand OSHA / ISO / GMP regulations</li>
            <li>Check audit readiness with AI-powered violation detection</li>
            <li>Auto-generate compliance reports</li>
            <li>Send safety reminders to floor staff</li>
            <li>Highlight risky behavior and missing logs</li>
            <li>Conduct training assessments for employees</li>
            <li>Classify and tag documents automatically</li>
          </ul>
          <p className="coming-soon-note">
            We're working hard to bring you this powerful compliance management tool. 
            Stay tuned for updates!
          </p>
        </div>
      </div>
    </div>
  );
};

