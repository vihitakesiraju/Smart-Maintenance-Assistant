import React, { useState } from 'react';
import { UploadArea } from './UploadArea';
import { MetricsPanel } from './MetricsPanel';
import { FileList } from './FileList';
import './Sidebar.css';

type TabType = 'upload' | 'files' | 'metrics';

export const Sidebar: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('upload');

  return (
    <aside className="sidebar">
      <div className="sidebar-tabs">
        <button
          className={`sidebar-tab ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          📤 Upload
        </button>
        <button
          className={`sidebar-tab ${activeTab === 'files' ? 'active' : ''}`}
          onClick={() => setActiveTab('files')}
        >
          📁 Files
        </button>
        <button
          className={`sidebar-tab ${activeTab === 'metrics' ? 'active' : ''}`}
          onClick={() => setActiveTab('metrics')}
        >
          📊 Metrics
        </button>
      </div>

      <div className="sidebar-content">
        {activeTab === 'upload' && (
          <div className="sidebar-section">
            <h2>📚 Upload Manuals</h2>
            <UploadArea />
          </div>
        )}

        {activeTab === 'files' && (
          <div className="sidebar-section">
            <h2>📁 Uploaded Files</h2>
            <FileList />
          </div>
        )}

        {activeTab === 'metrics' && (
          <div className="sidebar-section">
            <h2>📊 Performance Metrics</h2>
            <MetricsPanel />
          </div>
        )}
      </div>
    </aside>
  );
};

