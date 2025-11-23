import React from 'react';

export default function MoodTools() {
  return (
    <div className="rounded-3xl bg-white text-neutral-800 p-4 shadow-sm border border-[#F3D9D0]">
      <h3 className="text-base md:text-lg font-semibold text-neutral-800 mb-1">Mood Tools</h3>
      <p className="text-sm text-neutral-600 mb-4">Quick self-care tools to try right now.</p>
      <div className="space-y-2">
        <div className="flex items-center gap-2 text-sm text-neutral-700">
          <span className="text-[#FF6F7D]">•</span>
          <span>Breathing exercise (2 min)</span>
        </div>
        <div className="flex items-center gap-2 text-sm text-neutral-700">
          <span className="text-[#FF6F7D]">•</span>
          <span>Grounding technique</span>
        </div>
        <div className="flex items-center gap-2 text-sm text-neutral-700">
          <span className="text-[#FF6F7D]">•</span>
          <span>Short journaling prompt</span>
        </div>
      </div>
    </div>
  );
}
