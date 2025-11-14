import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ChatProvider } from './contexts/ChatContext';
import { AuthProvider } from './contexts/AuthContext';
import { Homepage } from './components/Homepage';
import { RegisterForm } from './components/RegisterForm';
import { LoginForm } from './components/LoginForm';
import { DashboardSelect } from './components/DashboardSelect';
import { MaintenanceDashboard } from './components/MaintenanceDashboard';
import { ComplianceDashboard } from './components/ComplianceDashboard';
import { ProtectedRoute } from './components/ProtectedRoute';
import { PublicRoute } from './components/PublicRoute';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public routes - redirect to dashboard-select if logged in */}
          <Route 
            path="/home" 
            element={
              <PublicRoute>
                <HomepageWrapper />
              </PublicRoute>
            } 
          />
          <Route 
            path="/login" 
            element={
              <PublicRoute>
                <LoginWrapper />
              </PublicRoute>
            } 
          />
          <Route 
            path="/register" 
            element={
              <PublicRoute>
                <RegisterWrapper />
              </PublicRoute>
            } 
          />

          {/* Protected routes - require authentication */}
          <Route 
            path="/dashboard-select" 
            element={
              <ProtectedRoute>
                <DashboardSelect />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/dashboard/maintenance" 
            element={
              <ProtectedRoute>
                <ChatProvider>
                  <MaintenanceDashboard />
                </ChatProvider>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/dashboard/compliance" 
            element={
              <ProtectedRoute>
                <ComplianceDashboard />
              </ProtectedRoute>
            } 
          />

          {/* Default redirect */}
          <Route path="/" element={<Navigate to="/home" replace />} />
          <Route path="*" element={<Navigate to="/home" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

// Wrapper components for routes
function HomepageWrapper() {
  return <Homepage />;
}

function LoginWrapper() {
  return <LoginForm />;
}

function RegisterWrapper() {
  return <RegisterForm />;
}

export default App;

