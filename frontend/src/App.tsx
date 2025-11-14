import { useState, useEffect } from 'react';
import * as React from 'react';
import { ChatProvider } from './contexts/ChatContext';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Homepage } from './components/Homepage';
import { RegisterForm } from './components/RegisterForm';
import { LoginForm } from './components/LoginForm';
import { MaintenanceDashboard } from './components/MaintenanceDashboard';
import { ComplianceDashboard } from './components/ComplianceDashboard';
import './App.css';

type AppView = 'homepage' | 'register' | 'login' | 'dashboard-select' | 'maintenance' | 'compliance';

function AppContent() {
  const { isAuthenticated, loading } = useAuth();
  const [currentView, setCurrentView] = useState<AppView>('homepage');
  const [selectedDashboard, setSelectedDashboard] = useState<'maintenance' | 'compliance' | null>(null);

  useEffect(() => {
    // Wait for auth to load
    if (loading) return;

    // If authenticated, redirect to dashboard (skip homepage)
    if (isAuthenticated) {
      if (!selectedDashboard) {
        setCurrentView('dashboard-select');
      } else {
        setCurrentView(selectedDashboard);
      }
    } else {
      // Not authenticated - show homepage
      setCurrentView('homepage');
      setSelectedDashboard(null);
    }
  }, [isAuthenticated, selectedDashboard, loading]);

  const handleTryDemo = () => {
    if (isAuthenticated) {
      setSelectedDashboard('maintenance');
      setCurrentView('maintenance');
    } else {
      setCurrentView('register');
    }
  };

  const handleContactSales = () => {
    window.location.href = `mailto:sales@nexmaint.ai?subject=Contact Sales - NexMaint AI&body=Hello,%0D%0A%0D%0AI am interested in learning more about NexMaint AI. Please contact me.`;
  };

  const handleScheduleDemo = () => {
    window.location.href = `mailto:demo@nexmaint.ai?subject=Schedule Demo - NexMaint AI&body=Hello,%0D%0A%0D%0AI would like to schedule a demo of NexMaint AI. Please let me know your availability.`;
  };

  const handleRegisterSuccess = () => {
    setCurrentView('dashboard-select');
  };

  const handleLoginSuccess = () => {
    setCurrentView('dashboard-select');
  };

  const handleSelectMaintenance = () => {
    setSelectedDashboard('maintenance');
    setCurrentView('maintenance');
  };

  const handleSelectCompliance = () => {
    setSelectedDashboard('compliance');
    setCurrentView('compliance');
  };

  // Dashboard selection screen
  if (currentView === 'dashboard-select') {
  return <DashboardSelectView />;

}
function DashboardSelectView() {
    const { logout: logoutAuth, user: authUser } = useAuth();
    const [showUserMenu, setShowUserMenu] = useState(false);
    const userMenuRef = React.useRef<HTMLDivElement>(null);

    // Close menu when clicking outside
    React.useEffect(() => {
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

    const handleLogout = () => {
      logoutAuth();
      setShowUserMenu(false);
    };

    return (
      <div className="dashboard-select-container">
        <div className="dashboard-select-header">
          <h1>Welcome to NexMaint AI</h1>
          {authUser && (
            <div className="user-menu-container" ref={userMenuRef}>
              <button 
                className="user-menu-button" 
                onClick={() => setShowUserMenu(!showUserMenu)}
              >
                <span className="user-avatar">{authUser.email.charAt(0).toUpperCase()}</span>
                <span className="user-email">{authUser.email}</span>
                <span className="dropdown-arrow">▼</span>
              </button>
              {showUserMenu && (
                <div className="user-menu-dropdown">
                  <div className="user-menu-info">
                    <div className="user-menu-item">
                      <strong>{authUser.company_name}</strong>
                    </div>
                    <div className="user-menu-item">
                      <small>{authUser.role}</small>
                    </div>
                    <div className="user-menu-item">
                      <small>{authUser.location}</small>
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
        <div className="dashboard-select-content">
          <p>Choose your assistant:</p>
          <div className="dashboard-select-grid">
            <div className="dashboard-select-card" onClick={handleSelectMaintenance}>
              <div className="dashboard-select-icon">🔧</div>
              <h2>Maintenance Assistant</h2>
              <p>Predictive intelligence and real-time guidance for your maintenance operations</p>
              <button className="btn-primary">Access Dashboard</button>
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
  }

  // Registration form
  if (currentView === 'register') {
    return (
      <RegisterForm
        onSuccess={handleRegisterSuccess}
        onBack={() => setCurrentView('homepage')}
        onSwitchToLogin={() => setCurrentView('login')}
      />
    );
  }

  // Login form
  if (currentView === 'login') {
    return (
      <LoginForm
        onSuccess={handleLoginSuccess}
        onBack={() => setCurrentView('homepage')}
        onSwitchToRegister={() => setCurrentView('register')}
      />
    );
  }

  // Maintenance Dashboard
  if (currentView === 'maintenance') {
    return (
      <ChatProvider>
        <MaintenanceDashboard />
      </ChatProvider>
    );
  }

  // Compliance Dashboard
  if (currentView === 'compliance') {
    return <ComplianceDashboard />;
  }

  // Show loading state while checking authentication
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center', 
        height: '100vh',
        background: '#f8fafc'
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>⚡</div>
          <p style={{ color: '#64748b' }}>Loading...</p>
        </div>
      </div>
    );
  }

  // Homepage (default - only shown when not authenticated)
  return (
    <Homepage
      onTryDemo={handleTryDemo}
      onContactSales={handleContactSales}
      onScheduleDemo={handleScheduleDemo}
      onLogin={() => setCurrentView('login')}
    />
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;

