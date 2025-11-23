import React, { useState, useCallback, useEffect } from 'react';
import ChatWindow from '../components/ChatWindow';
import NewChatAndEpdsColumn from '../components/NewChatAndEpdsColumn';
import RightSidebar from '../components/RightSidebar';
import MobileToolbar from '../components/MobileToolbar';
import { fetchChatSessions, deleteConversation, createNewSession } from '../api';

export default function CompanionPage({ userId, language, onLanguageChange, conversationKey, cachedMessages, onCacheUpdate }) {
  const [insights, setInsights] = useState({
    category: '–',
    mood: 'Neutral',
    intent: '–',
    riskLevel: 'Unknown',
    responseTime: '–'
  });

  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [loadingSessions, setLoadingSessions] = useState(false);

  // Load sessions on mount
  useEffect(() => {
    async function loadSessions() {
      if (!userId) return;
      
      try {
        setLoadingSessions(true);
        const data = await fetchChatSessions(userId);
        setSessions(data);
        
        // Optionally set the most recent session as current
        if (data.length > 0 && !currentSessionId) {
          // Don't auto-select, let user choose
          // setCurrentSessionId(data[0].id);
        }
      } catch (err) {
        console.error('Failed to load sessions:', err);
      } finally {
        setLoadingSessions(false);
      }
    }
    
    loadSessions();
  }, [userId]);

  // Handle analysis updates from ChatWindow
  // This callback receives the raw analysis from the backend response
  const handleAnalysisUpdate = useCallback((analysis, category, timeMs) => {
    // Format category consistently
    const formatCategory = (cat) => {
      if (!cat || cat === '–') return '–';
      return cat
        .toLowerCase()
        .split(/[\s_]+/)
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
    };
    
    setInsights(prev => ({
      ...prev,
      category: formatCategory(category || prev.category),
      mood: analysis?.mood || prev.mood,
      intent: analysis?.intent || prev.intent,
      riskLevel: analysis?.risk_level_text || prev.riskLevel,
      responseTime: timeMs !== null && timeMs !== undefined ? `${timeMs}ms` : prev.responseTime,
    }));
  }, []);

  const handleNewSession = useCallback(async () => {
    try {
      // Create new session on backend
      const newSession = await createNewSession(userId, language);
      
      // Add to sessions list at the top
      setSessions(prev => [newSession, ...prev]);
      
      // Set as active session
      setCurrentSessionId(newSession.id);
    } catch (err) {
      console.error('Failed to create new session:', err);
      alert('Failed to create new conversation. Please try again.');
    }
  }, [userId, language]);

  const handleSelectSession = useCallback((sessionId) => {
    setCurrentSessionId(sessionId);
  }, []);

  const handleSessionCreated = useCallback(async (newSessionId) => {
    setCurrentSessionId(newSessionId);
    
    // Refresh session list
    try {
      const data = await fetchChatSessions(userId);
      setSessions(data);
    } catch (err) {
      console.error('Failed to refresh sessions:', err);
    }
  }, [userId]);

  const handleDeleteConversation = useCallback(async (id) => {
    if (!window.confirm("Delete this conversation? This can't be undone.")) return;
    try {
      await deleteConversation(id, userId);
      setSessions(prev => prev.filter(c => c.id !== id));
      if (currentSessionId === id) {
        setCurrentSessionId(null);
      }
    } catch (err) {
      console.error("Delete conversation failed", err);
      alert("Failed to delete conversation. Please try again.");
    }
  }, [currentSessionId, userId]);

  return (
    <main className="min-h-screen bg-[#FFF7F2]">
      <div className="mx-auto max-w-7xl px-4 py-6 grid gap-6 
                      lg:grid-cols-[minmax(0,0.25fr),minmax(0,0.5fr),minmax(0,0.25fr)]
                      grid-cols-1">
        
        {/* LEFT COLUMN: New Chat + EPDS (desktop: order-1, mobile: order-1) */}
        <section className="space-y-4 lg:order-1 order-1">
          <NewChatAndEpdsColumn
            onCreateNew={handleNewSession}
            userId={userId}
            sessionId={currentSessionId}
            language={language}
          />
        </section>

        {/* CENTER COLUMN: MAIN CHAT (desktop: order-2, mobile: order-3) */}
        <section className="lg:order-2 order-3">
          {/* Mobile toolbar - shown only on mobile */}
          <MobileToolbar
            onCreateNew={handleNewSession}
            userId={userId}
            sessionId={currentSessionId}
            language={language}
            insights={insights}
          />
          
          <ChatWindow
            userId={userId}
            language={language}
            onLanguageChange={onLanguageChange}
            conversationKey={conversationKey}
            cachedMessages={cachedMessages}
            onCacheUpdate={onCacheUpdate}
            onAnalysisUpdate={handleAnalysisUpdate}
            sessionId={currentSessionId}
            onSessionIdChange={handleSessionCreated}
          />
        </section>

        {/* RIGHT COLUMN: Conversations + Mood Tools + Insights (desktop: order-3, mobile: order-2) */}
        <section className="space-y-4 lg:order-3 order-2">
          <RightSidebar
            sessions={sessions}
            activeSessionId={currentSessionId}
            onSelectSession={handleSelectSession}
            onDeleteSession={handleDeleteConversation}
            onNewSession={handleNewSession}
            loading={loadingSessions}
            insights={insights}
          />
        </section>
      </div>
    </main>
  );
}
