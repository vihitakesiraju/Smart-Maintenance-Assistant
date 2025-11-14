import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMetrics } from '../hooks/useMetrics';
import { useAuth } from '../contexts/AuthContext';
import './Header.css';

interface HeaderProps {
  onBackToHome?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ onBackToHome }) => {
  const { metrics } = useMetrics();
  const { user, logout, isAuthenticated } = useAuth();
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

  const statusText = metrics
    ? metrics.total_queries > 0
      ? `${metrics.total_queries} queries processed`
      : 'Ready'
    : 'Loading metrics...';

  const handleLogout = () => {
    logout();
    setShowUserMenu(false);
    navigate('/home');
  };

  const handleBack = () => {
    if (onBackToHome) {
      onBackToHome();
    } else {
      navigate('/dashboard-select');
    }
  };

  return (
    <header className="header">
      <div className="header-content">
        <button className="back-to-home-btn" onClick={handleBack} title="Back to Dashboard">
          ←
        </button>
        <div>
          <h1>⚡ NexMaint AI</h1>
          <p className="subtitle">Smarter machines. Safer operations.</p>
        </div>
      </div>
      <div className="header-right">
        <div className="metrics-badge">
          <span>{statusText}</span>
        </div>
        {isAuthenticated && user && (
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
    </header>
  );
};

