import React, { useState, useRef, useEffect } from 'react';
import { useChatContext } from '../contexts/ChatContext';
import { Message } from './Message';
import './Chat.css';

export const Chat: React.FC = () => {
  const [inputValue, setInputValue] = useState('');
  const [latencyIndicator, setLatencyIndicator] = useState<string>('');
  const { messages, isLoading, sendMessage, messagesEndRef } = useChatContext();
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const message = inputValue.trim();
    setInputValue('');

    try {
      const result = await sendMessage(message);
      if (result?.latency) {
        updateLatencyIndicator(result.latency);
      }
    } catch (error) {
      console.error('Error sending message:', error);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const updateLatencyIndicator = (latency: number) => {
    if (latency <= 1.5) {
      setLatencyIndicator(`✓ Fast response (${latency.toFixed(3)}s)`);
    } else {
      setLatencyIndicator(`⚠ Slow response (${latency.toFixed(3)}s)`);
    }

    setTimeout(() => {
      setLatencyIndicator('');
    }, 3000);
  };

  const showWelcome = messages.length === 0;

  return (
    <main className="chat-container">
      <div className="chat-messages">
        {showWelcome && (
          <div className="welcome-message">
            <h2>Welcome to Smart Maintenance Assistant</h2>
            <p>Ask me anything about crusher unit maintenance. I can help with:</p>
            <ul>
              <li>Operating procedures</li>
              <li>Troubleshooting issues</li>
              <li>Maintenance schedules</li>
              <li>Safety guidelines</li>
              <li>Parts and specifications</li>
            </ul>
            <p className="tip">
              💡 Tip: Upload maintenance manuals in PDF format to enhance my knowledge base.
            </p>
          </div>
        )}
        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        <form className="input-wrapper" onSubmit={handleSubmit}>
          <input
            ref={inputRef}
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask a question about crusher maintenance..."
            disabled={isLoading}
            autoComplete="off"
            className="message-input"
          />
          <button type="submit" className="send-button" disabled={isLoading || !inputValue.trim()}>
            <span>Send</span>
          </button>
        </form>
        <div className="input-footer">
          {latencyIndicator && (
            <span
              className="latency-indicator"
              style={{
                color:
                  latencyIndicator.startsWith('✓')
                    ? 'var(--success)'
                    : 'var(--warning)',
              }}
            >
              {latencyIndicator}
            </span>
          )}
        </div>
      </div>
    </main>
  );
};

