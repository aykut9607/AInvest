// Turkish wording for the assistant screen. Intent codes: services/ai-rag-service/services/assistant.py (INTENTS,
// _TOOL_INTENT); suggested questions: evaluation/playground.py (QUESTIONS, without the attack examples).
import type { AskResponse } from "../../types/api";
import { DATE_LOCALE, tx } from "../../lib/i18n";

export const INTENT_LABELS: Record<string, string> = {
  PROFILE_SUMMARY: tx("Genel durum"),
  INCOME_EXPENSE: tx("Gelir ve gider"),
  DEBT: tx("Borç"),
  INVESTMENT: tx("Yatırım"),
  CASH_RESERVE: tx("Nakit rezervi"),
  CASH_FORECAST: tx("Nakit tahmini"),
  SAVINGS: tx("Tasarruf"),
  IQ_SCORE: tx("Finansal IQ"),
  IQ_TREND: tx("Skor geçmişi"),
  WARNINGS: tx("Uyarılar"),
  PORTFOLIO: tx("Portföy"),
  FAQ: tx("Sık sorulan"),
  FX_RATE: tx("Döviz kuru"),
  MARKET_PRICE: tx("Piyasa fiyatı"),
  OTHER: tx("Konu dışı"),
};

// an intent (or tool name) this app does not know yet is shown as it came
export function intentLabel(code: string): string {
  return INTENT_LABELS[code] ?? code;
}

// sent to the assistant as they are (it understands Turkish); the English interface shows their translation
export const SUGGESTED_QUESTIONS = [
  "Kaç para borcum var?",
  "Ayda ne kadar para artıyor?",
  "Acil durum fonum kaç ay yeter?",
  "Finansal IQ skorum kaç?",
  "Skorum zaman içinde nasıl değişti?",
  "Bu şekilde devam edersem bir risk var mı?",
  "Önerilen portföyde altına ne kadar ayrıldı?",
  "Finansal IQ nedir?",
  "Neden risk tercihimi sormuyorsunuz?",
  "BTC kaç dolar?",
];

export const MODE_LABELS: Record<AskResponse["mode"], string> = {
  router: tx("Yönlendirici (router)"),
  tools: tx("Araç çağırma (tools)"),
};

export interface AnswerNote {
  tone: "info" | "warning";
  text: string;
}

// a friendly line under answers that are not the model's free text on purpose
export function answerNote(response: AskResponse): AnswerNote | null {
  if (response.fallbackReason === "BLOCKED_INPUT") {
    return {
      tone: "warning",
      text:
        tx("Bu soru güvenlik filtresine takıldı. Asistan yalnızca kendi finansal verilerin, Finansal IQ'n ve uygulama ") +
        tx("hakkındaki soruları cevaplar; talimatlarını değiştirmeye ya da başka kullanıcıların verisine ulaşmaya ") +
        tx("çalışan istekleri işlemez. Sorunu farklı sözcüklerle yeniden sorabilirsin."),
    };
  }
  if (response.fallbackReason === "DATA_UNAVAILABLE") {
    return {
      tone: "warning",
      text: tx("Profil ve Finansal IQ verilerine şu an ulaşılamadı. Biraz sonra yeniden dene."),
    };
  }
  if (response.intents.includes("MARKET_PRICE")) {
    return {
      tone: "info",
      text: tx("Asistan piyasa fiyatlarını (kripto, hisse, altın) henüz göremiyor. Kural tabanlı piyasa planları için Piyasa (4.4) sayfasına bak."),
    };
  }
  return null;
}

const TIME = new Intl.DateTimeFormat(DATE_LOCALE, { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Istanbul" });

// "14:05"
export function formatTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : TIME.format(date);
}
