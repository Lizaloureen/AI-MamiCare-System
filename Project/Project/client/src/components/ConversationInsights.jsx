import React, { useState, useEffect } from 'react';

export default function ConversationInsights({ 
  category = '–', 
  mood = 'Neutral', 
  intent = '–', 
  riskLevel = 'Unknown', 
  responseTime = '–' 
}) {
  const [prevRisk, setPrevRisk] = useState(riskLevel);
  const [riskChanged, setRiskChanged] = useState(false);

  // Detect when risk level changes and trigger animation
  useEffect(() => {
    if (prevRisk !== riskLevel && prevRisk !== 'Unknown') {
      setRiskChanged(true);
      const timer = setTimeout(() => setRiskChanged(false), 1200);
      return () => clearTimeout(timer);
    }
    setPrevRisk(riskLevel);
  }, [riskLevel, prevRisk]);

  // Determine risk badge styling based on risk level
  const riskTone = 
    riskLevel === 'HIGH_RISK'
      ? 'bg-red-50 text-red-700'
      : riskLevel === 'MODERATE_RISK'
      ? 'bg-amber-50 text-amber-700'
      : riskLevel === 'LOW_RISK'
      ? 'bg-emerald-50 text-emerald-700'
      : 'bg-slate-50 text-slate-500';

  // Format category badge with new categories
  const getCategoryBadge = () => {
    const cat = category ? category.toUpperCase() : '';
    if (cat === 'CRISIS') return 'bg-red-50 text-red-700';
    if (cat === 'SUPPORT' || cat === 'EMOTIONAL') return 'bg-amber-50 text-amber-700';
    if (cat === 'GREETING') return 'bg-teal-50 text-teal-700';
    if (cat === 'OUTOFSCOPE') return 'bg-purple-50 text-purple-700';
    if (cat === 'SMALLTALK') return 'bg-blue-50 text-blue-700';
    if (cat === 'CHECKIN') return 'bg-green-50 text-green-700';
    if (cat === 'INFORMATIONAL') return 'bg-blue-50 text-blue-700';
    if (cat === '–' || cat === 'OTHER') return 'bg-slate-50 text-slate-500';
    return 'bg-slate-50 text-slate-700';
  };

  // Format risk level for display
  const formatRiskLevel = (risk) => {
    if (risk === 'HIGH_RISK') return 'HIGH RISK';
    if (risk === 'MODERATE_RISK') return 'MODERATE RISK';
    if (risk === 'LOW_RISK') return 'LOW RISK';
    if (risk === 'UNKNOWN') return 'Unknown';
    return risk || 'Unknown';
  };

  // Format intent for display
  const formatIntent = (intentValue) => {
    if (!intentValue || intentValue === '–') return '–';
    if (intentValue === 'out_of_scope') return 'Out of scope';
    if (intentValue === 'small_talk') return 'Small talk';
    if (intentValue === 'maternal_support') return 'Maternal support';
    if (intentValue === 'suicidal_ideation') return 'Crisis support';
    if (intentValue === 'anxiety_pregnancy') return 'Pregnancy anxiety';
    if (intentValue === 'low_energy') return 'Low energy';
    // Convert underscores to spaces and capitalize
    return intentValue.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  // Capitalize and format text
  const capitalize = (str) => 
    str && str !== '–' && str !== 'Unknown' 
      ? str.charAt(0).toUpperCase() + str.slice(1).toLowerCase() 
      : str || '–';

  return (
    <section className="rounded-3xl bg-white text-neutral-800 p-4 shadow-sm transition-all duration-300 border border-[#F3D9D0]">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-lg font-semibold text-neutral-800">Conversation Insights</h3>
        {riskChanged && (
          <span className="text-xs font-medium text-[#FF6F7D] animate-pulse">Updated</span>
        )}
      </div>
      <p className="text-sm text-neutral-600 mb-4">Real-time analysis of mood, intent, and safety.</p>

      <div className="space-y-3">
        {/* Insights Grid */}
        <div className="grid grid-cols-2 gap-3">
          {/* Category */}
          <div className="p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0]">
            <dt className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Category</dt>
            <dd className={`text-sm font-semibold mt-1 inline-flex items-center rounded-full px-2.5 py-1 text-xs ${getCategoryBadge()}`}>
              {category}
            </dd>
          </div>

          {/* Mood */}
          <div className="p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0]">
            <dt className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Mood</dt>
            <dd className="text-sm font-semibold text-neutral-700 mt-1">
              {capitalize(mood)}
            </dd>
          </div>

          {/* Intent */}
          <div className="p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0]">
            <dt className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Intent</dt>
            <dd className="text-sm font-semibold text-neutral-700 mt-1">
              {formatIntent(intent)}
            </dd>
          </div>

          {/* Risk Level - with animation on change */}
          <div className={`p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0] transition-all duration-300 ${riskChanged ? 'ring-2 ring-offset-1' : ''}`}
               style={riskChanged ? { ringColor: riskLevel === 'HIGH_RISK' || riskLevel === 'HIGH RISK' ? '#dc2626' : riskLevel === 'MODERATE_RISK' || riskLevel === 'MODERATE RISK' ? '#f59e0b' : '#10b981' } : {}}>
            <dt className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Risk Level</dt>
            <dd className={`mt-1 inline-flex items-center rounded-full px-3 py-1.5 text-xs font-bold transition-all duration-300 ${riskTone} ${riskChanged ? 'scale-105' : 'scale-100'}`}>
              {formatRiskLevel(riskLevel)}
            </dd>
          </div>
        </div>

        {/* Response Time */}
        <div className="p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0]">
          <dt className="text-xs font-semibold text-neutral-500 uppercase tracking-wide">Response Time</dt>
          <dd className="text-sm font-semibold text-neutral-700 mt-1">
            {responseTime}
          </dd>
        </div>
      </div>

      {/* Crisis alert - with fade-in animation */}
      {(riskLevel === 'HIGH_RISK' || riskLevel === 'HIGH RISK' || category === 'CRISIS' || category === 'Crisis') && (
        <div className={`mt-4 p-4 bg-red-50 border-l-4 border-red-600 rounded-lg animate-fadeIn`}>
          <div className="flex items-start gap-2">
            <span className="text-2xl flex-shrink-0">🚨</span>
            <div>
              <p className="font-bold text-red-900 text-sm mb-1">CRISIS ALERT</p>
              <p className="text-red-800 text-xs leading-relaxed">
                Immediate professional help recommended. Please reach out to a trusted person or call <strong>1190</strong> (Befrienders Kenya).
              </p>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
