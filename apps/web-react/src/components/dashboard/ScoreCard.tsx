import { Link } from "react-router-dom";
import { formatDateTime } from "../../lib/format";
import { SEGMENT_MEANINGS } from "../../lib/labels";
import { ROUTES } from "../../lib/routes";
import Card from "../Card";
import SegmentBadge from "../SegmentBadge";
import type { DashboardResult } from "./dashboardData";
import ScoreRing from "./ScoreRing";
import { tx } from "../../lib/i18n";

// the score itself: ring + hero number, segment with its range and meaning, when it was calculated
export default function ScoreCard({ result }: { result: DashboardResult }) {
  const version = result.factorBreakdown?.version;
  return (
    <Card title={tx("Finansal IQ skorun")} className="score-card">
      <div className="score-card-body">
        <ScoreRing score={result.score} segment={result.segment} />
        <div className="score-card-details">
          <SegmentBadge segment={result.segment} withRange size="lg" />
          <p>{SEGMENT_MEANINGS[result.segment]}</p>
          <p className="text-sm text-muted">
            {result.calculatedAt ? tx("Hesaplanma: {0}", formatDateTime(result.calculatedAt)) : tx("Az önce hesaplandı")}
            {version ? tx(" · Skor kuralları {0}", version) : ""}
          </p>
          <div>
            <Link className="btn btn-secondary btn-sm" to={ROUTES.profile}>
              {tx("Profili düzenle")}
            </Link>
          </div>
        </div>
      </div>
    </Card>
  );
}
