import { useId, type ReactNode } from "react";
import { tx } from "../lib/i18n";

export interface DaySelectProps {
  label: string;
  // "" = no day, otherwise "1".."31"
  value: string;
  onChange: (value: string) => void;
  emptyLabel?: string;
  hint?: ReactNode;
  name?: string;
}

const DAYS = Array.from({ length: 31 }, (_, index) => String(index + 1));

// day of the month (1-31) with an empty choice; 31 means the last day in shorter months
export default function DaySelect({ label, value, onChange, emptyLabel = tx("Günü yok"), hint, name }: DaySelectProps) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  return (
    <div className="field">
      <label className="field-label" htmlFor={id}>
        {label}
      </label>
      <select id={id} name={name} className="select" value={value} aria-describedby={hintId} onChange={(event) => onChange(event.target.value)}>
        <option value="">{emptyLabel}</option>
        {DAYS.map((day) => (
          <option key={day} value={day}>
            {tx("Ayın")} {day}{tx(". günü")}
          </option>
        ))}
      </select>
      {hint ? (
        <p id={hintId} className="field-hint">
          {hint}
        </p>
      ) : null}
    </div>
  );
}
