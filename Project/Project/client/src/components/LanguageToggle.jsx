import React from 'react';

export default function LanguageToggle({ selected, onChange }) {
  const langs = [
    { id: "en", label: "EN", title: "English" },
    { id: "sw", label: "SW", title: "Kiswahili" },
    { id: "ki", label: "KI", title: "Kikuyu" },
  ];

  return (
    <div className="inline-flex rounded-full bg-[#FDEBE5] p-1 gap-1">
      {langs.map((lang) => (
        <button
          key={lang.id}
          type="button"
          title={lang.title}
          onClick={() => onChange(lang.id)}
          className={
            "px-3 py-1 rounded-full text-xs font-medium transition-all " +
            (selected === lang.id
              ? "bg-white text-[#17212B] shadow-sm"
              : "text-[#5F6C80] hover:text-[#17212B]")
          }
        >
          {lang.label}
        </button>
      ))}
    </div>
  );
}
