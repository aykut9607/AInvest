import type { Lang } from "./strings";

// Strings of the assistant screen. Intent codes: services/ai-rag-service/services/assistant.py;
// suggested questions follow the web app (apps/web-react/src/components/assistant/assistantLabels.ts).
const tr = {
  title: "Asistan",
  intro: "Finansal durumunla ilgili bir soru sor. Asistan kendi verilerinle cevaplar; her soru ayrı cevaplanır.",
  suggestionsTitle: "Örnek sorular",
  suggestions: [
    "Kaç para borcum var?",
    "Ayda ne kadar para artıyor?",
    "Acil durum fonum kaç ay yeter?",
    "Finansal IQ skorum kaç?",
    "Skorum zaman içinde nasıl değişti?",
    "Bu şekilde devam edersem bir risk var mı?",
    "Önerilen portföyde altına ne kadar ayrıldı?",
    "Dolar kuru kaç?",
    "Finansal IQ nedir?",
  ],
  placeholder: "Sorunu yaz…",
  send: "Gönder",
  clear: "Konuşmayı temizle",
  you: "Sen",
  assistant: "Asistan",
  thinking: "Asistan düşünüyor… Yerel model bir cevap için 20–60 saniye düşünebilir.",
  templateBadge: "Şablon cevap",
  retry: "Tekrar sor",
  rateLimited: (seconds: number | null) =>
    `Dakikada en fazla 10 soru sorulabilir. ${seconds ? `${seconds} saniye sonra` : "Bir dakika sonra"} tekrar gönderebilirsin; sorun kutuda duruyor.`,
  blockedNote:
    "Bu soru güvenlik filtresine takıldı. Asistan yalnızca kendi finansal verilerin, Finansal IQ'n ve uygulama hakkındaki soruları cevaplar. Sorunu farklı sözcüklerle yeniden sorabilirsin.",
  dataUnavailableNote: "Profil ve Finansal IQ verilerine şu an ulaşılamadı. Biraz sonra yeniden dene.",
  marketPriceNote: "Asistan kripto, hisse ve altın fiyatlarını henüz göremiyor. Kural tabanlı piyasa planları Piyasa sekmesinde.",
  intents: {
    PROFILE_SUMMARY: "Genel durum",
    INCOME_EXPENSE: "Gelir ve gider",
    DEBT: "Borç",
    INVESTMENT: "Yatırım",
    CASH_RESERVE: "Nakit rezervi",
    SAVINGS: "Tasarruf",
    IQ_SCORE: "Finansal IQ",
    IQ_TREND: "Skor geçmişi",
    WARNINGS: "Uyarılar",
    PORTFOLIO: "Portföy",
    FAQ: "Sık sorulan",
    FX_RATE: "Döviz kuru",
    MARKET_PRICE: "Piyasa fiyatı",
    OTHER: "Konu dışı",
  } as Record<string, string>,
};

const en: typeof tr = {
  title: "Assistant",
  intro: "Ask a question about your finances. The assistant answers from your own data (in Turkish); each question is answered on its own.",
  suggestionsTitle: "Sample questions",
  suggestions: [
    "How much debt do I have?",
    "How much money is left each month?",
    "How many months does my emergency fund last?",
    "What is my Financial IQ score?",
    "How has my score changed over time?",
    "Is there a risk if I keep going like this?",
    "How much goes to gold in the suggested portfolio?",
    "What is the USD rate?",
    "What is Financial IQ?",
  ],
  placeholder: "Type your question…",
  send: "Send",
  clear: "Clear conversation",
  you: "You",
  assistant: "Assistant",
  thinking: "The assistant is thinking… The local model can take 20–60 seconds to answer.",
  templateBadge: "Template answer",
  retry: "Ask again",
  rateLimited: (seconds: number | null) =>
    `You can ask at most 10 questions a minute. You can send again ${seconds ? `in ${seconds} seconds` : "in a minute"}; your question is still in the box.`,
  blockedNote:
    "This question was stopped by the safety filter. The assistant only answers questions about your own finances, your Financial IQ and the app. Try asking in different words.",
  dataUnavailableNote: "Your profile and Financial IQ data could not be reached right now. Try again shortly.",
  marketPriceNote: "The assistant cannot see crypto, stock or gold prices yet. Rule-based market plans are in the Market tab.",
  intents: {
    PROFILE_SUMMARY: "Overview",
    INCOME_EXPENSE: "Income & expenses",
    DEBT: "Debt",
    INVESTMENT: "Investments",
    CASH_RESERVE: "Cash reserve",
    SAVINGS: "Savings",
    IQ_SCORE: "Financial IQ",
    IQ_TREND: "Score history",
    WARNINGS: "Warnings",
    PORTFOLIO: "Portfolio",
    FAQ: "FAQ",
    FX_RATE: "Exchange rate",
    MARKET_PRICE: "Market price",
    OTHER: "Off topic",
  },
};

export const assistantStrings: Record<Lang, typeof tr> = { tr, en };
