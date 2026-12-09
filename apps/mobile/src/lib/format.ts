// small formatters; grouping by regex instead of Intl so the output is the same on every JS engine

// 12500.4 -> "12,500 TL"
export function formatMoney(value: number): string {
  const rounded = Math.round(value);
  const sign = rounded < 0 ? "-" : "";
  const grouped = String(Math.abs(rounded)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return `${sign}${grouped} TL`;
}

// "2026-12-08" or "2026-12-08T10:00:00Z" -> "08.12.2026"; anything else is shown as received
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "";
  const match = iso.match(/^(\d{4})-(\d{2})-(\d{2})/);
  return match ? `${match[3]}.${match[2]}.${match[1]}` : iso;
}
