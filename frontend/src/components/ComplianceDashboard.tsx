import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Dashboard.css';

export const ComplianceDashboard: React.FC = () => {
  const { logout, user } = useAuth();
  const navigate = useNavigate();
  const [showUserMenu, setShowUserMenu] = useState(false);
  const userMenuRef = useRef<HTMLDivElement>(null);

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (userMenuRef.current && !userMenuRef.current.contains(event.target as Node)) {
        setShowUserMenu(false);
      }
    };

    if (showUserMenu) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [showUserMenu]);

  const handleBackToDashboard = () => {
    navigate('/dashboard-select');
  };

  const handleLogout = () => {
    logout();
    setShowUserMenu(false);
    navigate('/home');
  };

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <div className="dashboard-header-content">
          <button className="back-to-home-btn" onClick={handleBackToDashboard} title="Back to Dashboard">
            ←
          </button>
          <div>
            <h1>🛡️ Compliance Assistant</h1>
            <p className="subtitle">Smarter machines. Safer operations.</p>
          </div>
        </div>
        {user && (
          <div className="user-menu-container" ref={userMenuRef}>
            <button 
              className="user-menu-button" 
              onClick={() => setShowUserMenu(!showUserMenu)}
            >
              <span className="user-avatar">{user.email.charAt(0).toUpperCase()}</span>
              <span className="user-email">{user.email}</span>
              <span className="dropdown-arrow">▼</span>
            </button>
            {showUserMenu && (
              <div className="user-menu-dropdown">
                <div className="user-menu-info">
                  <div className="user-menu-item">
                    <strong>{user.company_name}</strong>
                  </div>
                  <div className="user-menu-item">
                    <small>{user.role}</small>
                  </div>
                  <div className="user-menu-item">
                    <small>{user.location}</small>
                  </div>
                </div>
                <div className="user-menu-divider"></div>
                <button className="user-menu-item logout-button" onClick={handleLogout}>
                  Logout
                </button>
              </div>
            )}
          </div>
        )}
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

