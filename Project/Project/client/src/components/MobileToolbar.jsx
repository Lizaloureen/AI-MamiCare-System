import React, { useState } from 'react';
import EpdsPanel from './EpdsPanel';
import MoodTools from './MoodTools';
import ConversationInsights from './ConversationInsights';

export default function MobileToolbar({ 
  onCreateNew, 
  userId,
  sessionId, 
  language,
  insights 
}) {
  const [showEpds, setShowEpds] = useState(false);
  const [showTools, setShowTools] = useState(false);

  return (
    <div className="lg:hidden mb-3">
      {/* Compact button bar */}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={onCreateNew}
          className="flex-1 rounded-full bg-[#FF6F7D] text-white text-xs font-semibold py-2 shadow-sm hover:bg-[#ff5a6b] transition-colors"
        >
          + New chat
        </button>
        <button
          type="button"
          onClick={() => {
            setShowEpds(!showEpds);
            setShowTools(false);
          }}
          className="px-4 rounded-full bg-white border border-[#F3D9D0] text-neutral-700 text-xs font-semibold py-2 shadow-sm hover:bg-[#FFF7F2] transition-colors"
        >
          EPDS
        </button>
        <button
          type="button"
          onClick={() => {
            setShowTools(!showTools);
            setShowEpds(false);
          }}
          className="px-4 rounded-full bg-white border border-[#F3D9D0] text-neutral-700 text-xs font-semibold py-2 shadow-sm hover:bg-[#FFF7F2] transition-colors"
        >
          Tools
        </button>
      </div>

      {/* Expandable sections */}
      {showEpds && (
        <div className="mt-3 animate-fadeIn">
          <EpdsPanel userId={userId} sessionId={sessionId} language={language} />
        </div>
      )}

      {showTools && (
        <div className="mt-3 space-y-3 animate-fadeIn">
          <MoodTools />
          <ConversationInsights 
            category={insights.category}
            mood={insights.mood}
            intent={insights.intent}
            riskLevel={insights.riskLevel}
            responseTime={insights.responseTime}
          />
        </div>
      )}
    </div>
  );
}
