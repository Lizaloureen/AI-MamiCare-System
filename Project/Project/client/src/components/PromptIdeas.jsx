import React from 'react';

export default function PromptIdeas({ title = 'Need ideas?', prompts = [] }) {
  return (
    <div className="rounded-3xl bg-neutral-900 text-neutral-50 p-4 shadow-sm">
      <h3 className="text-base md:text-lg font-semibold text-neutral-50 mb-1">{title}</h3>
      <p className="text-sm text-neutral-300 mb-4">Try a prompt to get started.</p>
      <div className="flex flex-col gap-2">
        {prompts.length > 0 ? (
          prompts.map((p) => (
            <button 
              key={p} 
              type="button" 
              className="text-left rounded-full border border-neutral-700 px-4 py-2 bg-neutral-800 text-neutral-200 hover:bg-neutral-700 transition text-sm"
            >
              {p}
            </button>
          ))
        ) : (
          <div className="text-sm text-neutral-400 italic">Try typing: "I'm feeling…"</div>
        )}
      </div>
    </div>
  );
}
