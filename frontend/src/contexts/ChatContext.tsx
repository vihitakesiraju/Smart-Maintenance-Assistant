import React, { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react';
import type { ChatMessage } from '../types';
import { ApiService } from '../services/api';

interface ChatContextType {
  messages: ChatMessage[];
  isLoading: boolean;
  conversationId: string | null;
  sendMessage: (content: string) => Promise<{ latency?: number }>;
  submitFeedback: (messageId: string, conversationId: string, isHelpful: boolean, comment?: string) => Promise<void>;
  addSystemMessage: (content: string) => void;
  messagesEndRef: React.RefObject<HTMLDivElement>;
}

const ChatContext = createContext<ChatContextType | undefined>(undefined);

export const ChatProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const sendMessage = useCallback(async (content: string): Promise<{ latency?: number }> => {
    if (!content.trim() || isLoading) return {};

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      content: content.trim(),
      type: 'user',
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    const loadingMessage: ChatMessage = {
      id: `loading-${Date.now()}`,
      content: 'Thinking...',
      type: 'assistant',
      timestamp: new Date().toISOString(),
      isLoading: true,
    };

    setMessages((prev) => [...prev, loadingMessage]);

    try {
      // const startTime = Date.now();
      const response = await ApiService.sendMessage({
        message: content.trim(),
        conversation_id: conversationId,
      });

      // const latency = (Date.now() - startTime) / 1000;

      setConversationId(response.conversation_id);

      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        content: response.answer,
        type: 'assistant',
        sources: response.sources,
        latency: response.latency,
        timestamp: response.timestamp,
        conversationId: response.conversation_id,
        feedbackSubmitted: false,
      };

      setMessages((prev) =>
        prev
          .filter((msg) => !msg.isLoading)
          .concat(assistantMessage)
      );

      return { latency: response.latency };
    } catch (error) {
      console.error('Error sending message:', error);

      const errorMessage: ChatMessage = {
        id: `error-${Date.now()}`,
        content: 'Sorry, I encountered an error. Please try again.',
        type: 'assistant',
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) =>
        prev
          .filter((msg) => !msg.isLoading)
          .concat(errorMessage)
      );

      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [conversationId, isLoading]);

  const addSystemMessage = useCallback((content: string) => {
    const systemMessage: ChatMessage = {
      id: `system-${Date.now()}`,
      content,
      type: 'assistant',
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, systemMessage]);
  }, []);

  const submitFeedback = useCallback(
    async (messageId: string, targetConversationId: string, isHelpful: boolean, comment?: string) => {
      if (!targetConversationId) {
        return;
      }

      try {
        await ApiService.submitFeedback({
          conversation_id: targetConversationId,
          is_helpful: isHelpful,
          comment,
        });

        setMessages((prev) =>
          prev.map((msg) => {
            if (msg.id === messageId) {
              return {
                ...msg,
                feedbackSubmitted: true,
              };
            }
            return msg;
          })
        );
      } catch (error) {
        console.error('Error submitting feedback:', error);
        addSystemMessage('Feedback could not be recorded. Please try again later.');
      }
    },
    [addSystemMessage]
  );

  return (
    <ChatContext.Provider
      value={{
        messages,
        isLoading,
        conversationId,
        sendMessage,
        submitFeedback,
        addSystemMessage,
        messagesEndRef,
      }}
    >
      {children}
    </ChatContext.Provider>
  );
};

export const useChatContext = () => {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error('useChatContext must be used within a ChatProvider');
  }
  return context;
};

