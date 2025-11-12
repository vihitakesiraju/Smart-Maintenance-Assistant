import React, { useState } from 'react';
import type { ChatMessage } from '../types';
import { useChatContext } from '../contexts/ChatContext';
import './Message.css';

interface MessageProps {
  message: ChatMessage;
}

export const Message: React.FC<MessageProps> = ({ message }) => {
  const { submitFeedback } = useChatContext();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [comment, setComment] = useState('');

  const handleFeedback = async (isHelpful: boolean) => {
    if (!message.conversationId || message.feedbackSubmitted || isSubmitting) {
      return;
    }

    setIsSubmitting(true);
    try {
      await submitFeedback(
        message.id,
        message.conversationId,
        isHelpful,
        comment.trim() ? comment.trim() : undefined
      );
    } catch (error) {
      console.error('Feedback submission failed', error);
    } finally {
      setIsSubmitting(false);
      setComment('');
    }
  };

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
      {message.type === 'assistant' && !message.isLoading && message.conversationId && (
        <div className="message-feedback">
          {message.feedbackSubmitted ? (
            <span className="feedback-thanks">Thank you for your feedback!</span>
          ) : (
            <>
              <span className="feedback-label">Was this helpful?</span>
              <div className="feedback-actions">
                <button
                  className="feedback-button helpful"
                  onClick={() => handleFeedback(true)}
                  disabled={isSubmitting}
                >
                  Yes
                </button>
                <button
                  className="feedback-button not-helpful"
                  onClick={() => handleFeedback(false)}
                  disabled={isSubmitting}
                >
                  No
                </button>
              </div>
              <input
                type="text"
                className="feedback-comment"
                value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="Optional comment"
                disabled={isSubmitting}
              />
            </>
          )}
        </div>
      )}
    </div>
  );
};

