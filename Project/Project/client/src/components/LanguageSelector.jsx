import { LANGUAGE_OPTIONS } from "../constants/uiCopy";

export default function LanguageSelector({ value, onChange, label }) {
  return (
    <label className="language-selector">
      <span>{label}</span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="language-dropdown"
      >
        {LANGUAGE_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
