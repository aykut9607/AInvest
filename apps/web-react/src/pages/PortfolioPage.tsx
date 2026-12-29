import { useCallback, useState } from "react";
import { Link } from "react-router-dom";
import { getLatestIq } from "../api/iqApi";
import { computePortfolioProposal, getPortfolioOptions, getPortfolioProposal, getSavedPreferences, portfolioSource } from "../api/portfolioApi";
import { useAuth } from "../auth/useAuth";
import Card from "../components/Card";
import EmptyState from "../components/EmptyState";
import ErrorBox from "../components/ErrorBox";
import Notice from "../components/Notice";
import PageHeader from "../components/PageHeader";
import SegmentBadge from "../components/SegmentBadge";
import Spinner from "../components/Spinner";
import ExplainPortfolio from "../components/portfolio/ExplainPortfolio";
import InvestableSteps from "../components/portfolio/InvestableSteps";
import OptionPicker from "../components/portfolio/OptionPicker";
import ProposalView from "../components/portfolio/ProposalView";
import RiskPicker from "../components/portfolio/RiskPicker";
import TrAssetReturns from "../components/portfolio/TrAssetReturns";
import { missingChoices, parsePreferences, type PortfolioPreferences } from "../components/portfolio/preferences";
import { clampRisk, maxRiskForSegment, riskRank } from "../components/portfolio/risk";
import { ceilingReasons, riskCeiling, serviceCeilingNote } from "../components/portfolio/serviceText";
import { usePreferences } from "../components/portfolio/usePreferences";
import { formatDateTime } from "../lib/format";
import { INSTITUTION_STYLE_LABELS, LEVEL_LABELS, PORTFOLIO_OPTION_LABELS } from "../lib/labels";
import { ROUTES } from "../lib/routes";
import { useAsync } from "../lib/useAsync";
import type { IqResult } from "../types/api";
import "../components/portfolio/portfolio.css";
import { tx } from "../lib/i18n";

function ProposalSection({ latestIq }: { latestIq: IqResult }) {
  const proposal = useAsync(useCallback((signal: AbortSignal) => getPortfolioProposal({ signal }), []));

  if (proposal.loading && proposal.data === undefined) return <Spinner layout="block" label={tx("Öneri yükleniyor…")} />;
  if (proposal.error) return <ErrorBox title={tx("Öneri yüklenemedi")} error={proposal.error} onRetry={proposal.reload} />;
  if (!proposal.data) {
    return (
      <EmptyState
        title={tx("Henüz önerin yok")}
        description={tx("Portföy türünü ve risk seviyeni seçtikten sonra Portföy servisi önerini hesaplar.")}
      />
    );
  }
  return (
    <div className="stack-lg">
      <ProposalView result={proposal.data} latestIq={latestIq} />
      <hr className="divider" />
      <div className="stack-sm">
        <h3 className="proposal-subtitle">{tx("Koçun açıklaması")}</h3>
        <ExplainPortfolio />
      </div>
    </div>
  );
}

function PortfolioContent({ latestIq, userId }: { latestIq: IqResult; userId: string | undefined }) {
  const serviceOptions = useAsync(useCallback((signal: AbortSignal) => getPortfolioOptions({ signal }), []));
  const options = serviceOptions.data ?? null;
  const ceiling = riskCeiling(latestIq.segment, options);
  const unavailable = options?.unavailableOptions ?? [];
  const { preferences: tab, update: updateTab } = usePreferences(userId);
  // nothing chosen in this tab yet: start from the choice saved at the Portfolio Service (another tab, another day, the seed script)
  const saved = useAsync(useCallback((signal: AbortSignal) => getSavedPreferences({ signal }).catch(() => null), []));
  const stored = tab.option === null && saved.data ? parsePreferences(saved.data) : tab;
  const update = (patch: Partial<PortfolioPreferences>) => updateTab({ ...stored, ...patch });
  // a stored option the service does not offer yet counts as not chosen
  const preferences = stored.option && unavailable.includes(stored.option) ? { ...stored, option: null } : stored;
  const riskLevel = clampRisk(preferences.riskLevel, ceiling);
  const segmentCeiling = maxRiskForSegment(latestIq.segment);
  const lowered = options !== null && riskRank(ceiling) < riskRank(segmentCeiling);
  const missing = missingChoices({ ...preferences, riskLevel });
  const sample = portfolioSource() === "mock";
  const [version, setVersion] = useState(0);
  const [computing, setComputing] = useState(false);
  const [computeError, setComputeError] = useState<unknown>(null);
  const ready = missing.length === 0 && preferences.option !== null && riskLevel !== null;

  async function compute() {
    if (!ready || preferences.option === null || riskLevel === null) return;
    setComputing(true);
    setComputeError(null);
    try {
      await computePortfolioProposal({ ...preferences, option: preferences.option, riskLevel });
      setVersion((v) => v + 1);
    } catch (error) {
      setComputeError(error);
    } finally {
      setComputing(false);
    }
  }

  const chosen = [
    preferences.option ? PORTFOLIO_OPTION_LABELS[preferences.option] : null,
    preferences.option === "INSTITUTION" && preferences.institutionStyle ? INSTITUTION_STYLE_LABELS[preferences.institutionStyle] : null,
    riskLevel ? `${LEVEL_LABELS[riskLevel]} risk` : null,
  ].filter(Boolean);

  return (
    <>
      <Card tone="muted" as="div" className="iq-strip">
        <div className="iq-strip-inner">
          <div className="iq-strip-score">
            <span className="iq-strip-label">{tx("Finansal IQ'n")}</span>
            <span className="iq-strip-value">{latestIq.score}</span>
            <SegmentBadge segment={latestIq.segment} withRange />
          </div>
          <p className="text-sm text-secondary">
            {tx("Son hesaplama")} {formatDateTime(latestIq.updatedAt || latestIq.createdAt)}{tx(". Risk tavanın bu skora göre belirlenir.")}{" "}
            <Link to={ROUTES.profile}>{tx("Profili güncelle")}</Link>
          </p>
        </div>
      </Card>

      <Card title={tx("1. Portföy türünü seç")} subtitle={tx("Dört seçenekten birini seç; dağılımı Portföy servisi hesaplar.")}>
        <OptionPicker
          preferences={preferences}
          onChange={update}
          unavailable={unavailable}
          styleInfo={options?.institutionStyleInfo ?? []}
        />
      </Card>

      {serviceOptions.error ? (
        <ErrorBox title={tx("Portföy seçenekleri yüklenemedi")} error={serviceOptions.error} onRetry={serviceOptions.reload} />
      ) : null}

      <Card title={tx("2. Risk seviyeni seç")} subtitle={tx("Finansal IQ'n ve finansal durumun, seçebileceğin en yüksek seviyeyi belirler.")}>
        <RiskPicker
          value={riskLevel}
          ceiling={ceiling}
          onChange={(level) => update({ riskLevel: level })}
          note={lowered ? serviceCeilingNote(latestIq.segment, ceiling) : undefined}
          reasons={ceilingReasons(options)}
        />
      </Card>

      {options ? (
        <Card title={tx("3. Yatırılabilir tutarın")} subtitle={tx("Öneriyi hesaplamadan önce, Portföy servisinin bu tutarları nasıl bulduğu adım adım.")}>
          <InvestableSteps iqScore={options.iqScore} investable={options.investable} />
        </Card>
      ) : null}

      <Notice title={missing.length === 0 ? tx("Seçimin hazır") : tx("Seçimin eksik")}>
        <p>
          {missing.length === 0 ? `${chosen.join(" · ")}. ` : tx("Eksik: {0}. ", missing.join(", "))}
          {sample
            ? tx("Seçimlerin şimdilik yalnızca bu sekmede saklanıyor; Portföy servisi hazır olduğunda ona gönderilecek ve önerin onlara göre hesaplanacak.")
            : preferences.option === "AINVEST"
              ? tx("AInvest önerisi bir dağılım değil; algoritmanın sanal işlemleri Piyasa (4.4) sayfasında.")
              : tx("Öneriyi hesapla dediğinde seçimin Portföy servisine kaydedilir ve dağılımı servis hesaplar.")}
        </p>
        {sample || preferences.option === "AINVEST" ? null : (
          <div className="cluster">
            <button type="button" className="btn btn-primary" onClick={compute} disabled={!ready || computing}>
              {computing ? tx("Hesaplanıyor…") : tx("Öneriyi hesapla")}
            </button>
          </div>
        )}
      </Notice>
      {computeError ? <ErrorBox title={tx("Öneri hesaplanamadı")} error={computeError} onRetry={compute} /> : null}

      <Card title={tx("Öneri")} subtitle={sample ? undefined : tx("Portföy servisinin hesapladığı son önerin.")}>
        {/* a new key after each computed proposal reloads the latest one */}
        <ProposalSection key={version} latestIq={latestIq} />
      </Card>
    </>
  );
}

// Portfolio (CLAUDE.md 8.4): the user picks an option and a risk level up to the IQ ceiling; the Portfolio Service
// computes the allocation and the Coach explains it. With VITE_PORTFOLIO_SOURCE=mock the proposal is the schema's sample.
export default function PortfolioPage() {
  const { session } = useAuth();
  const latest = useAsync(useCallback((signal: AbortSignal) => getLatestIq({ signal }), []));

  return (
    <div className="page">
      <PageHeader
        title={tx("Portföy")}
        description={tx("Finansal IQ'nu gördükten sonra portföy türünü ve risk seviyeni seç; dağılımı Portföy servisi hesaplar, koç açıklar.")}
      />
      {latest.loading && latest.data === undefined ? (
        <Spinner layout="block" label={tx("Finansal IQ yükleniyor…")} />
      ) : latest.error ? (
        <ErrorBox title={tx("Finansal IQ sonucun yüklenemedi")} error={latest.error} onRetry={latest.reload} />
      ) : !latest.data ? (
        <Card>
          <EmptyState
            title={tx("Önce Finansal IQ skorunu hesapla")}
            description={tx("Portföy seçenekleri ve risk tavanı Finansal IQ skoruna göre belirlenir. Profilini doldurup skorunu hesapladıktan sonra buraya dön.")}
            action={
              <Link className="btn btn-primary" to={ROUTES.profile}>
                {tx("Profile git")}
              </Link>
            }
          />
        </Card>
      ) : (
        <PortfolioContent latestIq={latest.data} userId={session?.userId} />
      )}
      {/* informational, the same for everyone: shown with or without a score */}
      <TrAssetReturns />
    </div>
  );
}
