import React, { useState, useRef } from 'react';
import { ApiService } from '../services/api';
import { useChatContext } from '../contexts/ChatContext';
import './UploadArea.css';

export const UploadArea: React.FC = () => {
  const { addSystemMessage } = useChatContext();
  const [uploadStatus, setUploadStatus] = useState<{
    message: string;
    type: 'success' | 'error' | '';
  }>({ message: '', type: '' });
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setUploadStatus({ message: 'Please upload a PDF file.', type: 'error' });
      return;
    }

    setIsUploading(true);
    setUploadStatus({ message: 'Uploading and processing...', type: '' });

    try {
      const response = await ApiService.uploadFile(file);
      setUploadStatus({
        message: `✓ Successfully processed ${response.chunks} chunks from ${response.filename}`,
        type: 'success',
      });

      // Add system message to chat
      addSystemMessage(
        `Manual "${response.filename}" has been uploaded and processed. I can now answer questions based on this document.`
      );
      
      // Trigger a refresh of the file list (if parent component handles it)
      // This will be handled by the FileList component's auto-refresh
    } catch (error) {
      setUploadStatus({
        message: 'Error uploading file. Please try again.',
        type: 'error',
      });
      console.error('Upload error:', error);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleButtonClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="upload-area">
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        onChange={handleFileSelect}
        style={{ display: 'none' }}
        disabled={isUploading}
      />
      <button
        className="upload-button"
        onClick={handleButtonClick}
        disabled={isUploading}
      >
        <span>📄 {isUploading ? 'Uploading...' : 'Choose PDF File'}</span>
      </button>
      {uploadStatus.message && (
        <div className={`upload-status ${uploadStatus.type}`}>
          {uploadStatus.message}
        </div>
      )}
    </div>
  );
};

