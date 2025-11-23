import React, { createContext, useContext, useState, useCallback } from 'react';

const ChatContext = createContext(null);

export function ChatProvider({ children }) {
  const [insights, setInsights] = useState({
    category: 'Unknown',
    mood: 'Neutral',
    intent: 'Unknown',
    risk: 'Unknown',
    responseTimeMs: 0,
  });

  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [loadingSessions, setLoadingSessions] = useState(false);

  const updateInsights = useCallback((updates) => {
    setInsights(prev => ({
      ...prev,
      ...updates,
    }));
  }, []);

  const updateInsightsFromAnalysis = useCallback((analysis, category, timeMs) => {
    setInsights(prev => ({
      ...prev,
      ...(analysis?.sentiment && { mood: analysis.sentiment }),
      ...(analysis?.intent && { intent: analysis.intent }),
      ...(analysis?.risk_level_text && { risk: analysis.risk_level_text }),
      ...(category && { category }),
      ...(timeMs !== null && timeMs !== undefined && { responseTimeMs: timeMs }),
    }));
  }, []);

  const resetInsights = useCallback(() => {
    setInsights({
      category: 'Unknown',
      mood: 'Neutral',
      intent: 'Unknown',
      risk: 'Unknown',
      responseTimeMs: 0,
    });
  }, []);

  const value = {
    // Insights state
    insights,
    updateInsights,
    updateInsightsFromAnalysis,
    resetInsights,
    
    // Session state
    sessions,
    setSessions,
    currentSessionId,
    setCurrentSessionId,
    loadingSessions,
    setLoadingSessions,
  };

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  );
}

export function useChatContext() {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChatContext must be used within a ChatProvider');
  }
  return context;
}
