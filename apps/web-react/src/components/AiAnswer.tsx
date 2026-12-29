import { fallbackReasonLabel } from "../lib/labels";
import type { AiTextMeta, FallbackReason } from "../types/api";
import Badge, { type BadgeTone } from "./Badge";
import { tx } from "../lib/i18n";

export interface AiAnswerProps {
  // explanation / answer text from the AI response
  text: string;
  // the common fields of every AI text response (disclaimer, model, numbersVerified, fallbackUsed, fallbackReason)
  meta: AiTextMeta;
  // optional heading above the text (h3)
  title?: string;
  // Coach explanations (advisor, 12 Dec): only the first paragraph is shown, the rest opens with "Devamını oku".
  // Off for chat answers, where hiding half an answer would get in the way.
  collapsible?: boolean;
}

// a template answer for these reasons is the intended behaviour, not a failure
const EXPECTED_FALLBACKS: FallbackReason[] = ["NO_BREAKDOWN", "NO_DATA", "BLOCKED_INPUT", "UNSUPPORTED"];

// Renders an AI text with its provenance: which model wrote it, whether the numbers were verified against the data,
// and a "Şablon cevap" badge when the deterministic template was shown instead of the model's text. The response's
// disclaimer is not shown (product decision, 25 Nov: no disclaimer lines in the web UI).
export default function AiAnswer({ text, meta, title, collapsible = false }: AiAnswerProps) {
  const paragraphs = text
    .split(/\n{2,}|\n/)
    .map((part) => part.trim())
    .filter(Boolean);
  const reason = meta.fallbackReason;
  const fallbackTone: BadgeTone = reason && EXPECTED_FALLBACKS.includes(reason) ? "info" : "warning";

  return (
    <div className="ai-answer" data-testid="ai-answer">
      {title ? <h3>{title}</h3> : null}
      <div className="ai-answer-meta">
        {meta.fallbackUsed ? (
          <Badge tone={fallbackTone} dot title={tx("Modelin cevabı yerine kodun ürettiği sabit cevap gösterildi.")}>
            {tx("Şablon cevap")}{reason ? `: ${fallbackReasonLabel(reason)}` : ""}
          </Badge>
        ) : null}
        {meta.model ? <Badge title={tx("Cevabı yazan model")}>{tx("Model:")} {meta.model}</Badge> : null}
        {meta.numbersVerified ? (
          <Badge tone="good" dot title={tx("Metindeki her sayı hesaplanan veride de var.")}>
            {tx("Sayılar doğrulandı")}
          </Badge>
        ) : null}
      </div>
      <div className="ai-answer-text">
        {(collapsible ? paragraphs.slice(0, 1) : paragraphs).map((paragraph, index) => (
          <p key={index}>{paragraph}</p>
        ))}
        {/* advisor, 12 Dec: the text after the first paragraph opens and closes (<details>: no state, keyboard ready) */}
        {collapsible && paragraphs.length > 1 ? (
          <details className="ai-answer-more">
            <summary>
              <span className="ai-answer-more-open">{tx("Devamını oku (")}{paragraphs.length - 1} {tx("paragraf)")}</span>
              <span className="ai-answer-more-close">{tx("Kısalt")}</span>
            </summary>
            {paragraphs.slice(1).map((paragraph, index) => (
              <p key={index}>{paragraph}</p>
            ))}
          </details>
        ) : null}
      </div>
    </div>
  );
}
