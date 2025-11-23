import React from 'react';
import EpdsPanel from './EpdsPanel';

export default function NewChatAndEpdsColumn({ onCreateNew, userId, sessionId, language }) {
  return (
    <div className="space-y-4 hidden lg:block">
      <button
        type="button"
        onClick={onCreateNew}
        className="w-full rounded-full bg-[#FF6F7D] text-white text-sm font-semibold py-2.5 shadow-sm hover:bg-[#ff5a6b] transition-colors"
      >
        + New chat
      </button>

      <EpdsPanel userId={userId} sessionId={sessionId} language={language} />
    </div>
  );
}
