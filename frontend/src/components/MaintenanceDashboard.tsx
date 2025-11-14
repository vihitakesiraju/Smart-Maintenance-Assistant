import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { Chat } from './Chat';
import './Dashboard.css';

export const MaintenanceDashboard: React.FC = () => {
  const { logout } = useAuth();

  const handleLogout = () => {
    logout();
  };

  return (
    <div className="app-container">
      <Header onBackToHome={handleLogout} />
      <div className="main-content">
        <Sidebar />
        <Chat />
      </div>
    </div>
  );
};

