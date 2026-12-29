import { useCallback } from "react";
import { Link } from "react-router-dom";
import { explainScore } from "../../api/aiApi";
import { ROUTES } from "../../lib/routes";
import type { AiStatus } from "../../types/api";
import AiAnswer from "../AiAnswer";
import Badge from "../Badge";
import Button from "../Button";
import Card from "../Card";
import ErrorBox from "../ErrorBox";
import Spinner from "../Spinner";
import { MODEL_WAIT_LABEL, aiRateLimitMessage, aiStatusLine, type DashboardResult } from "./dashboardData";
import { useOnDemand, useRateLimitGate } from "./hooks";
import { tx } from "../../lib/i18n";

// The automatic explanation's state from /latest (aiStatus); nothing at all when the IQ service does not send one.
export function AiStatusNote({ status }: { status: AiStatus | null }) {
  const line = aiStatusLine(status);
  if (!line) return null;
  return (
    <p className="cluster text-sm text-secondary" role="status" data-testid="ai-status" data-status={status ?? undefined}>
      <Badge tone={line.tone} dot>
        {line.label}
      </Badge>
      <span>
        {line.text}
        {status === "INVALIDATED" ? (
          <>
            {" "}
            <Link to={ROUTES.profile}>{tx("Profilde “Kaydet ve hesapla”")}</Link> {tx("ile skorunu yeniden hesaplat.")}
          </>
        ) : null}
      </span>
    </p>
  );
}

// the explanation the AI already wrote for this result (aiStatus COMPLETE); only its text is stored, so no badges
const STORED_META = { disclaimer: "", model: null, numbersVerified: false, fallbackUsed: false, fallbackReason: null };

// Coach: POST /ai/explain-financial-iq with the result exactly as received, only when the user asks.
// Give it key={result.key} so a new result starts without the old answer.
export default function CoachCard({ result }: { result: DashboardResult }) {
  const run = useCallback(
    (signal: AbortSignal) =>
      explainScore(
        { score: result.score, segment: result.segment, factorBreakdown: result.factorBreakdown ?? undefined },
        { signal }
      ),
    [result.score, result.segment, result.factorBreakdown]
  );
  const coach = useOnDemand(run);
  const gate = useRateLimitGate(coach.error);
  const stored = result.aiStatus === "COMPLETE" ? result.aiExplanation : null;

  return (
    <Card title={tx("Koç")} subtitle={tx("Yapay zekâ koçu skorunu ve faktörlerini açıklar; yalnızca sen istediğinde çalışır.")}>
      <div className="stack" aria-busy={coach.loading || undefined}>
        <AiStatusNote status={result.aiStatus} />
        {!coach.data && stored ? <AiAnswer text={stored} meta={STORED_META} collapsible /> : null}
        {!coach.data && !coach.loading && !stored ? (
          <p className="text-secondary">
            {tx("Skorunun neden böyle olduğunu ve önce neyi iyileştirebileceğini öğrenmek için koça sor. Rakamlar senin verinden hesaplanır; koç yalnızca anlatır.")}
          </p>
        ) : null}
        <div className="cluster">
          <Button variant="primary" onClick={coach.start} loading={coach.loading} loadingLabel={tx("Açıklanıyor…")} disabled={gate.blocked}>
            {coach.data ? tx("Yeniden açıkla") : tx("Skorumu açıkla")}
          </Button>
          {coach.loading ? <Spinner size="sm" label={MODEL_WAIT_LABEL} /> : null}
        </div>
        <ErrorBox error={coach.error} title={tx("Açıklama alınamadı")} rateLimitMessage={aiRateLimitMessage} onRateLimitDone={gate.onDone} />
        {coach.data ? (
          <div className={coach.loading ? "is-refreshing" : undefined}>
            <AiAnswer title={tx("Koç")} text={coach.data.explanation} meta={coach.data} collapsible />
          </div>
        ) : null}
      </div>
    </Card>
  );
}
