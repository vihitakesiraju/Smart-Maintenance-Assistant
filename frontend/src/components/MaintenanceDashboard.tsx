import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { Chat } from './Chat';
import './Dashboard.css';

export const MaintenanceDashboard: React.FC = () => {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleBackToDashboard = () => {
    navigate('/dashboard-select');
  };

  return (
    <div className="app-container">
      <Header onBackToHome={handleBackToDashboard} />
      <div className="main-content">
        <Sidebar />
        <Chat />
      </div>
    </div>
  );
};

