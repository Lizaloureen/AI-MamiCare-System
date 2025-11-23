import React from 'react';

export default function SessionList({ 
  sessions, 
  currentSessionId, 
  onSelectSession, 
  onNewSession,
  onDeleteSession,
  loading 
}) {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    
    return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  };

  const getRiskColor = (riskLevel) => {
    if (riskLevel === 'HIGH_RISK') return 'bg-red-100 text-red-700';
    if (riskLevel === 'MODERATE_RISK') return 'bg-amber-100 text-amber-700';
    if (riskLevel === 'LOW_RISK') return 'bg-emerald-100 text-emerald-700';
    return 'bg-slate-100 text-slate-600';
  };

  if (loading) {
    return (
      <div className="bg-white rounded-3xl shadow-sm border border-[#F3D9D0] p-4">
        <div className="flex items-center justify-center py-4">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-[#FF6F7D]"></div>
          <span className="ml-2 text-sm text-slate-600">Loading sessions...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-3xl shadow-sm border border-[#F3D9D0] p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-slate-700">Your Conversations</h3>
        <button
          onClick={onNewSession}
          className="px-3 py-1.5 text-xs font-semibold text-white bg-[#FF6F7D] hover:bg-[#ff5a6b] rounded-full transition-colors shadow-sm"
          aria-label="Start new conversation"
        >
          + New Chat
        </button>
      </div>

      {sessions.length === 0 ? (
        <div className="text-center py-6 text-sm text-slate-500">
          <p>No conversations yet.</p>
          <p className="mt-1">Start a new chat to begin!</p>
        </div>
      ) : (
        <div className="space-y-2 max-h-[200px] overflow-y-auto">
          {sessions.map((session) => (
            <div
              key={session.id}
              className={`relative group w-full p-3 rounded-lg transition-all ${
                currentSessionId === session.id
                  ? 'bg-[#FFF7F2] border-2 border-[#FF6F7D] shadow-sm'
                  : 'bg-slate-50 border border-slate-200 hover:bg-slate-100'
              }`}
            >
              <button
                onClick={() => onSelectSession(session.id)}
                className="w-full text-left"
                aria-label={`Select conversation: ${session.title}`}
                aria-current={currentSessionId === session.id ? 'true' : 'false'}
              >
                <div className="flex items-start justify-between gap-2 pr-8">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-800 truncate">
                      {session.title}
                    </p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-xs text-slate-500">
                        {formatDate(session.last_updated_at)}
                      </span>
                      <span className="text-xs text-slate-400">•</span>
                      <span className="text-xs text-slate-500">
                        {session.message_count} messages
                      </span>
                    </div>
                  </div>
                  {session.last_risk_level && session.last_risk_level !== 'Unknown' && (
                    <span
                      className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${getRiskColor(
                        session.last_risk_level
                      )}`}
                    >
                      {session.last_risk_level === 'HIGH_RISK' && '🚨'}
                      {session.last_risk_level === 'MODERATE_RISK' && '⚠️'}
                      {session.last_risk_level === 'LOW_RISK' && '✓'}
                    </span>
                  )}
                </div>
              </button>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  onDeleteSession(session.id);
                }}
                className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded-full hover:bg-red-100 text-red-500 hover:text-red-600"
                aria-label="Delete conversation"
                title="Delete conversation"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
