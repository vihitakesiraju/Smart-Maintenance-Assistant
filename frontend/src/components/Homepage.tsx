import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Homepage.css';

// Import hero image - add your image file at: src/assets/images/hero-industrial.jpg
// Supported formats: .jpg, .jpeg, .png, .webp
// If you get an error, make sure the image file exists at the specified path
import heroImage from '../assets/images/hero-industrial.jpg';

interface HomepageProps {
  onTryDemo?: () => void;
  onContactSales?: () => void;
  onScheduleDemo?: () => void;
  onLogin?: () => void;
}

export const Homepage: React.FC<HomepageProps> = ({ onTryDemo, onContactSales, onScheduleDemo, onLogin }) => {
  const { isAuthenticated, user, logout } = useAuth();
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

  const handleLogout = () => {
    logout();
    setShowUserMenu(false);
  };
  return (
    <div className="homepage">
      {/* Navigation Bar */}
      <nav className="homepage-nav">
        <div className="nav-container">
          <div className="nav-logo">
            <div className="logo-icon">⚡</div>
            <span className="logo-text">NexMaint AI</span>
          </div>
          <div className="nav-links">
            <a href="#products" className="nav-link">Products</a>
            <a href="#features" className="nav-link">Features</a>
            {isAuthenticated ? (
              <div className="user-menu-container" ref={userMenuRef}>
                <button 
                  className="user-menu-button" 
                  onClick={() => setShowUserMenu(!showUserMenu)}
                >
                  <span className="user-avatar">{user?.email.charAt(0).toUpperCase()}</span>
                  <span className="user-email">{user?.email}</span>
                  <span className="dropdown-arrow">▼</span>
                </button>
                {showUserMenu && (
                  <div className="user-menu-dropdown">
                    <div className="user-menu-info">
                      <div className="user-menu-item">
                        <strong>{user?.company_name}</strong>
                      </div>
                      <div className="user-menu-item">
                        <small>{user?.role}</small>
                      </div>
                      <div className="user-menu-item">
                        <small>{user?.location}</small>
                      </div>
                    </div>
                    <div className="user-menu-divider"></div>
                    <button className="user-menu-item logout-button" onClick={handleLogout}>
                      Logout
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <>
                <button 
                  className="nav-button-secondary" 
                  onClick={() => {
                    if (onLogin) {
                      onLogin();
                    } else {
                      navigate('/login');
                    }
                  }}
                >
                  Login
                </button>
                <button 
                  className="nav-button" 
                  onClick={() => {
                    if (onContactSales) {
                      onContactSales();
                    } else {
                      window.location.href = `mailto:sales@nexmaint.ai?subject=Contact Sales - NexMaint AI&body=Hello,%0D%0A%0D%0AI am interested in learning more about NexMaint AI. Please contact me.`;
                    }
                  }}
                >
                  Contact Sales
                </button>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-container">
          <div className="hero-content">
            <div className="hero-badge">
              <span>AI-Powered Operations Platform</span>
            </div>
            <h1 className="hero-title">
              Transforming Industrial Operations with AI-Driven Maintenance & Compliance
            </h1>
            <p className="hero-description">
              NexMaint AI is an intelligent operations platform designed to empower factories, plants, and industrial teams with real-time insights, predictive intelligence, and automated compliance. Built on advanced LLM, RAG, and sensor-driven analytics, our system helps organizations eliminate unplanned downtime, prevent failures before they occur, and stay fully compliant with OSHA, ISO, and GMP standards—without manual effort.
            </p>
            <p className="hero-description">
              Whether it's troubleshooting a crusher, analyzing vibration trends, generating maintenance schedules, or preparing for an audit, NexMaint AI acts as your on-site digital expert. Technicians get step-by-step guidance, managers see risks before they escalate, and safety teams receive automatic alerts for violations and missing documentation.
            </p>
            <p className="hero-description">
              By combining predictive maintenance with automated compliance monitoring, NexMaint AI ensures your machines stay healthy, your workforce stays safe, and your operations stay audit-ready—every single day.
            </p>
            <div className="hero-buttons">
              <button 
                className="btn-primary" 
                onClick={() => {
                  if (onTryDemo) {
                    onTryDemo();
                  } else {
                    navigate('/register');
                  }
                }}
              >
                <span className="btn-icon">⚡</span>
                Get Started
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => {
                  if (onScheduleDemo) {
                    onScheduleDemo();
                  } else {
                    window.location.href = `mailto:demo@nexmaint.ai?subject=Schedule Demo - NexMaint AI&body=Hello,%0D%0A%0D%0AI would like to schedule a demo of NexMaint AI. Please let me know your availability.`;
                  }
                }}
              >
                Watch Demo
              </button>
            </div>
            <div className="hero-metrics">
              <div className="metric-item">
                <div className="metric-value">99.8%</div>
                <div className="metric-label">Uptime Achieved</div>
              </div>
              <div className="metric-item">
                <div className="metric-value">45%</div>
                <div className="metric-label">Cost Reduction</div>
              </div>
              <div className="metric-item">
                <div className="metric-value">100%</div>
                <div className="metric-label">Audit Ready</div>
              </div>
            </div>
          </div>
          <div className="hero-image">
            {heroImage ? (
              <img 
                src={heroImage} 
                alt="Modern industrial manufacturing facility with automated production line" 
                className="hero-image-img"
              />
            ) : (
              <div className="hero-image-placeholder">
                <div className="industrial-bg"></div>
                <p className="image-placeholder-text">Add hero-industrial.jpg to src/assets/images/</p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Products Section */}
      <section id="products" className="products-section">
        <div className="products-container">
          <div className="section-header">
            <button className="section-badge">Our Products</button>
            <h2 className="section-title">Two AI Assistants. One Powerful Platform.</h2>
            <p className="section-subtitle">
              Comprehensive solutions for maintenance and compliance, powered by cutting-edge AI technology.
            </p>
          </div>

          <div className="products-grid">
            {/* Maintenance Assistant Card */}
            <div className="product-card">
              <div className="product-card-header">
                <div className="product-icon maintenance-icon">🔧</div>
                <span className="product-badge available">Available Now</span>
              </div>
              <h3 className="product-title">Maintenance Assistant</h3>
              <p className="product-description">
                Predictive intelligence and real-time guidance for your maintenance operations
              </p>
              <div className="product-image maintenance-image">
                <div className="product-image-placeholder"></div>
              </div>
              <ul className="product-features">
                <li>
                  <span className="feature-icon">⚠️</span>
                  Predict machine failure (from sensor + manual logs)
                </li>
                <li>
                  <span className="feature-icon">📅</span>
                  Generate maintenance schedules
                </li>
                <li>
                  <span className="feature-icon">💬</span>
                  Troubleshoot issues in natural language
                </li>
                <li>
                  <span className="feature-icon">📊</span>
                  Analyze vibration, temperature, pressure patterns
                </li>
                <li>
                  <span className="feature-icon">📄</span>
                  Auto-create work orders
                </li>
                <li>
                  <span className="feature-icon">📦</span>
                  Recommend spare parts & downtime slots
                </li>
                <li>
                  <span className="feature-icon">🔍</span>
                  Detect anomalies in production data
                </li>
                <li>
                  <span className="feature-icon">👁️</span>
                  Guide technicians step-by-step with AR images
                </li>
              </ul>
              <button 
                className="product-button" 
                onClick={() => {
                  if (onTryDemo) {
                    onTryDemo();
                  } else {
                    navigate('/register');
                  }
                }}
              >
                Try Demo
              </button>
            </div>

            {/* Compliance Assistant Card */}
            <div className="product-card">
              <div className="product-card-header">
                <div className="product-icon compliance-icon">🛡️</div>
                <span className="product-badge coming-soon">Coming Soon</span>
              </div>
              <h3 className="product-title">Compliance Assistant</h3>
              <p className="product-description">
                Automated compliance monitoring and audit readiness for your industrial operations
              </p>
              <div className="product-image compliance-image">
                <div className="product-image-placeholder"></div>
              </div>
              <ul className="product-features">
                <li>
                  <span className="feature-icon">⚙️</span>
                  Read and understand OSHA / ISO / GMP regulations
                </li>
                <li>
                  <span className="feature-icon">✅</span>
                  Audit readiness checker (AI looks for violations)
                </li>
                <li>
                  <span className="feature-icon">📄</span>
                  Auto-generate compliance reports
                </li>
                <li>
                  <span className="feature-icon">🔔</span>
                  Send safety reminders to floor staff
                </li>
                <li>
                  <span className="feature-icon">⚠️</span>
                  Highlight risky behavior / missing logs
                </li>
                <li>
                  <span className="feature-icon">🎓</span>
                  Training assessments for employees
                </li>
                <li>
                  <span className="feature-icon">🏷️</span>
                  Document classification & tagging
                </li>
              </ul>
              <button className="product-button disabled" disabled>
                Coming Soon
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Why Choose Section */}
      <section id="features" className="why-choose-section">
        <div className="why-choose-container">
          <h2 className="section-title">Why Choose NexMaint AI?</h2>
          <div className="benefits-grid">
            <div className="benefit-card">
              <div className="benefit-icon">📈</div>
              <h3 className="benefit-title">Eliminate Downtime</h3>
              <p className="benefit-description">
                Predictive analytics catch failures before they happen, reducing unplanned downtime by up to 70%.
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">✅</div>
              <h3 className="benefit-title">Stay Compliant</h3>
              <p className="benefit-description">
                Automated monitoring ensures you're always audit-ready with OSHA, ISO, and GMP standards.
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">🧠</div>
              <h3 className="benefit-title">AI-Powered Insights</h3>
              <p className="benefit-description">
                Advanced LLM and RAG technology provides intelligent recommendations and real-time guidance.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="cta-container">
          <h2 className="cta-title">Ready to Transform Your Operations?</h2>
          <p className="cta-description">
            Join leading industrial organizations using NexMaint AI to reduce downtime, improve safety, and maintain compliance effortlessly.
          </p>
          <div className="cta-buttons">
            <button className="btn-cta-secondary" onClick={onScheduleDemo}>Schedule a Demo</button>
            <button className="btn-cta-primary" onClick={onContactSales}>Contact Sales</button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="homepage-footer">
        <div className="footer-container">
          <div className="footer-column">
            <div className="footer-logo">
              <div className="logo-icon">⚡</div>
              <span className="logo-text">NexMaint AI</span>
            </div>
            <p className="footer-tagline">Smarter machines. Safer operations.</p>
          </div>
          <div className="footer-column">
            <h4 className="footer-heading">Products</h4>
            <ul className="footer-links">
              <li><a href="#products">Maintenance Assistant</a></li>
              <li><a href="#products">Compliance Assistant</a></li>
            </ul>
          </div>
          <div className="footer-column">
            <h4 className="footer-heading">Company</h4>
            <ul className="footer-links">
              <li><a href="#about">About Us</a></li>
              <li><a href="#careers">Careers</a></li>
              <li><a href="#contact">Contact</a></li>
            </ul>
          </div>
          <div className="footer-column">
            <h4 className="footer-heading">Legal</h4>
            <ul className="footer-links">
              <li><a href="#privacy">Privacy Policy</a></li>
              <li><a href="#terms">Terms of Service</a></li>
            </ul>
          </div>
        </div>
        <div className="footer-bottom">
          <p>© 2025 NexMaint AI. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

