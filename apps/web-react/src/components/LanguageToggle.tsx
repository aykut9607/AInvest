import { lang, setLang, type Lang } from "../lib/i18n";

const OPTIONS: { value: Lang; label: string; name: string }[] = [
  { value: "tr", label: "TR", name: "Türkçe" },
  { value: "en", label: "EN", name: "English" },
];

// "TR | EN", as in the mobile app; the other language reloads the page
export default function LanguageToggle({ className = "" }: { className?: string }) {
  return (
    <div className={`language-toggle ${className}`.trim()} role="group" aria-label="Dil / Language">
      {OPTIONS.map(({ value, label, name }) => (
        <button key={value} type="button" lang={value} title={name} aria-label={name} aria-pressed={value === lang} onClick={() => setLang(value)}>
          {label}
        </button>
      ))}
    </div>
  );
}
