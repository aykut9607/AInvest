// small formatters; grouping by regex instead of Intl so the output is the same on every JS engine

// 12500.4 -> "12.500 TL" (Turkish, the default) or "12,500 TL" with "," (English); use t.formatMoney in screens
export function formatMoney(value: number, thousandsSeparator = "."): string {
  const rounded = Math.round(value);
  const sign = rounded < 0 ? "-" : "";
  const grouped = String(Math.abs(rounded)).replace(/\B(?=(\d{3})+(?!\d))/g, thousandsSeparator);
  return `${sign}${grouped} TL`;
}

// "2026-12-08" -> "08.12.2026"; a timestamp ("2026-12-08T22:30:00Z") is shown as the phone's local day, so a
// calculation made at 01:30 in Istanbul is not dated the day before; anything else is shown as received
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "";
  const match = iso.match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!match) return iso;
  if (iso.length > 10) {
    const date = new Date(iso);
    if (!Number.isNaN(date.getTime())) {
      const pad = (n: number) => String(n).padStart(2, "0");
      return `${pad(date.getDate())}.${pad(date.getMonth() + 1)}.${date.getFullYear()}`;
    }
  }
  return `${match[3]}.${match[2]}.${match[1]}`;
}
