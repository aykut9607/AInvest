import { useCallback } from "react";
import { explainAlerts } from "../../api/aiApi";
import type { AlertsExplanationResponse } from "../../types/api";
import AiAnswer from "../AiAnswer";
import Button from "../Button";
import ErrorBox from "../ErrorBox";
import Spinner from "../Spinner";
import { MODEL_WAIT_LABEL, aiRateLimitMessage } from "../dashboard/dashboardData";
import { useOnDemand, useRateLimitGate } from "../dashboard/hooks";
import { tx } from "../../lib/i18n";

export interface AlertsCoachViewProps {
  data: AlertsExplanationResponse | undefined;
  loading: boolean;
  error: unknown;
  // true while a 429 countdown runs (the same request would be refused again)
  blocked: boolean;
  onStart: () => void;
  onRateLimitDone?: () => void;
}

// The button, the wait, the error (429 with its countdown) and the answer; no state of its own (server-rendered in
// the tests).
export function AlertsCoachView({ data, loading, error, blocked, onStart, onRateLimitDone }: AlertsCoachViewProps) {
  return (
    <div className="stack" aria-busy={loading || undefined} data-testid="alerts-coach">
      <div className="cluster">
        <Button variant="secondary" onClick={onStart} loading={loading} loadingLabel={tx("Açıklanıyor…")} disabled={blocked}>
          {data ? tx("Yeniden açıklasın") : tx("Koç bu uyarıları açıklasın")}
        </Button>
        {loading ? <Spinner size="sm" label={MODEL_WAIT_LABEL} /> : null}
      </div>
      <ErrorBox error={error} title={tx("Açıklama alınamadı")} rateLimitMessage={aiRateLimitMessage} onRateLimitDone={onRateLimitDone} />
      {data ? (
        <div className={loading ? "is-refreshing" : undefined}>
          <AiAnswer title={tx("Koç")} text={data.explanation} meta={data} collapsible />
        </div>
      ) : null}
    </div>
  );
}

// "Koç bu uyarıları açıklasın": GET /ai/explain-alerts only when the user asks (the gateway allows 10 AI requests a
// minute per user and the local model may take a minute). The AI reads the warnings itself; nothing is sent from
// here. Give it a new key when the warnings change so an old answer is not shown for new warnings.
export default function AlertsCoach() {
  const run = useCallback((signal: AbortSignal) => explainAlerts({ signal }), []);
  const coach = useOnDemand(run);
  const gate = useRateLimitGate(coach.error);
  return (
    <AlertsCoachView
      data={coach.data}
      loading={coach.loading}
      error={coach.error}
      blocked={gate.blocked}
      onStart={coach.start}
      onRateLimitDone={gate.onDone}
    />
  );
}
