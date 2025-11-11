import React, { useState, useEffect } from 'react';
import { ApiService } from '../services/api';
import { useChatContext } from '../contexts/ChatContext';
import type { UploadedFile } from '../types';
import './FileList.css';

export const FileList: React.FC = () => {
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState<string | null>(null);
  const { addSystemMessage } = useChatContext();

  const loadFiles = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const response = await ApiService.listFiles();
      setFiles(response.files);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load files');
      console.error('Error loading files:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadFiles();
    // Refresh every 30 seconds
    const interval = setInterval(loadFiles, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleDelete = async (filename: string) => {
    if (!confirm(`Are you sure you want to delete "${filename}"? This will remove all chunks from the knowledge base.`)) {
      return;
    }

    try {
      setDeleting(filename);
      await ApiService.deleteFile(filename);
      addSystemMessage(`File "${filename}" has been deleted from the knowledge base.`);
      await loadFiles(); // Refresh the list
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete file');
      console.error('Error deleting file:', err);
    } finally {
      setDeleting(null);
    }
  };

  if (isLoading) {
    return (
      <div className="file-list">
        <div className="file-list-loading">Loading files...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="file-list">
        <div className="file-list-error">Error: {error}</div>
        <button onClick={loadFiles} className="retry-button">Retry</button>
      </div>
    );
  }

  if (files.length === 0) {
    return (
      <div className="file-list">
        <div className="file-list-empty">
          No files uploaded yet. Upload PDF manuals to get started.
        </div>
      </div>
    );
  }

  return (
    <div className="file-list">
      <div className="file-list-header">
        <span className="file-count">{files.length} file{files.length !== 1 ? 's' : ''}</span>
        <button onClick={loadFiles} className="refresh-button" title="Refresh list">
          🔄
        </button>
      </div>
      <div className="file-list-items">
        {files.map((file) => (
          <div key={file.filename} className="file-item">
            <div className="file-info">
              <div className="file-name">📄 {file.filename}</div>
              <div className="file-meta">
                {file.chunks} chunk{file.chunks !== 1 ? 's' : ''}
              </div>
            </div>
            <button
              onClick={() => handleDelete(file.filename)}
              disabled={deleting === file.filename}
              className="delete-button"
              title="Delete file"
            >
              {deleting === file.filename ? '⏳' : '🗑️'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

