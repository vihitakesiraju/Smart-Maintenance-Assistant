import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import '../App.css';

export const DashboardSelect: React.FC = () => {
  const { logout, user } = useAuth();
  const navigate = useNavigate();
  const [showUserMenu, setShowUserMenu] = useState(false);
  const userMenuRef = useRef<HTMLDivElement>(null);

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as Node;
      // Don't close if clicking inside the menu container
      if (userMenuRef.current && !userMenuRef.current.contains(target)) {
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

  const handleLogout = (e: React.MouseEvent<HTMLButtonElement>) => {
    e.preventDefault();
    e.stopPropagation();
    // Close menu first
    setShowUserMenu(false);
    // Logout and navigate
    logout();
    navigate('/home', { replace: true });
  };

  const handleSelectMaintenance = () => {
    navigate('/dashboard/maintenance');
  };

  const handleSelectCompliance = () => {
    navigate('/dashboard-select');
  };

  return (
    <div className="dashboard-select-container">
      <div className="dashboard-select-header">
        <h1>Welcome to NexMaint AI</h1>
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
                </div>
                <div className="user-menu-divider"></div>
                <button 
                  type="button"
                  className="user-menu-item logout-button" 
                  onClick={handleLogout}
                  disabled={false}
                >
                  Logout
                </button>
              </div>
            )}
          </div>
        )}
      </div>
      <div className="dashboard-select-content">
        <p>Choose your assistant:</p>
        <div className="dashboard-select-grid">
          <div className="dashboard-select-card" onClick={handleSelectMaintenance}>
            <div className="dashboard-select-icon">🔧</div>
            <h2>Maintenance Assistant</h2>
            <p>Predictive intelligence and real-time guidance for your maintenance operations</p>
            <button className="btn-primary">Try Apps</button>
          </div>
          <div className="dashboard-select-card coming-soon-card" onClick={handleSelectCompliance}>
            <div className="dashboard-select-icon">🛡️</div>
            <h2>Compliance Assistant</h2>
            <p>Automated compliance monitoring and audit readiness</p>
            <span className="coming-soon-badge">Coming Soon</span>
            <button className="btn-primary" disabled>Coming Soon</button>
          </div>
        </div>
      </div>
    </div>
  );
};

