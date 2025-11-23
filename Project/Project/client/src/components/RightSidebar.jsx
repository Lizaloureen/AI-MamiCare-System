import React from 'react';
import SessionList from './SessionList';
import MoodTools from './MoodTools';
import ConversationInsights from './ConversationInsights';

export default function RightSidebar({
  sessions,
  activeSessionId,
  onSelectSession,
  onDeleteSession,
  onNewSession,
  loading,
  insights
}) {
  return (
    <div className="space-y-4">
      {/* Desktop: always visible, Mobile: collapsible */}
      <div className="lg:block">
        <SessionList
          sessions={sessions}
          currentSessionId={activeSessionId}
          onSelectSession={onSelectSession}
          onDeleteSession={onDeleteSession}
          onNewSession={onNewSession}
          loading={loading}
        />
      </div>

      {/* Desktop: always visible, Mobile: hidden (shown in MobileToolbar) */}
      <div className="hidden lg:block">
        <MoodTools />
      </div>

      <div className="hidden lg:block">
        <ConversationInsights 
          category={insights.category}
          mood={insights.mood}
          intent={insights.intent}
          riskLevel={insights.riskLevel}
          responseTime={insights.responseTime}
        />
      </div>
    </div>
  );
}
