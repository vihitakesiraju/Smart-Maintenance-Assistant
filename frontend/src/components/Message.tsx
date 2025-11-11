import React from 'react';
import type { ChatMessage } from '../types';
import './Message.css';

interface MessageProps {
  message: ChatMessage;
}

export const Message: React.FC<MessageProps> = ({ message }) => {
  return (
    <div className={`message ${message.type}`}>
      <div className="message-content">
        {message.isLoading ? (
          <>
            <span className="loading"></span> {message.content}
          </>
        ) : (
          message.content
        )}
      </div>
      {message.sources && message.sources.length > 0 && (
        <div className="message-sources">
          <strong>Sources:</strong> {message.sources.join(', ')}
        </div>
      )}
      {message.latency !== undefined && (
        <div className="message-meta">
          <span>Response time: {message.latency.toFixed(3)}s</span>
        </div>
      )}
    </div>
  );
};

