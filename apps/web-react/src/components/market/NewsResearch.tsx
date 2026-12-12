import { useCallback, useState } from "react";
import { getNewsResearch } from "../../api/marketApi";
import { useAsync } from "../../lib/useAsync";
import type { NewsResearch, ResearchAsset, ResearchZone } from "../../types/market";
import Badge, { type BadgeTone } from "../Badge";
import Button from "../Button";
import Card from "../Card";
import EmptyState from "../EmptyState";
import ErrorBox from "../ErrorBox";
import Spinner from "../Spinner";
import { plain, pValue, signed } from "./text";

// Aykut's news and fear (VIX / Fear & Greed) study. Only the short intro is on the page; the study itself is
// fetched and shown after the user asks for it (Aykut: "do not show it directly").

export const RESEARCH_TITLE = "Araştırma: haberler ve korku";
export const RESEARCH_INTRO =
  "Bitcoin ve S&P 500'ün günlük tepe ve diplerinde haberlerin tonu ve piyasadaki korku (Bitcoin'de Korku-Açgözlülük endeksi, " +
  "S&P 500'de VIX) sıradan günlerle karşılaştırıldı. Kısaca: diplerde korku belirgin biçimde yüksekti, Bitcoin diplerinde haberler de " +
  "daha olumsuzdu; ama \"kötü haber geldi, al\" bir sinyal olarak işe yaramadı. Veri az: birkaç aylık haber, tek haber kanalı.";

const SIGNIFICANT = 0.05;
const ZONE: Record<ResearchZone, string> = { DIP: "Dipler", TOP: "Tepeler", ALL: "Bütün günler" };
const STRENGTH: Record<string, { label: string; tone: BadgeTone }> = {
  STRONG: { label: "güçlü", tone: "good" },
  MEDIUM: { label: "orta", tone: "info" },
  WEAK: { label: "zayıf", tone: "warning" },
  NONE: { label: "fark yok", tone: "neutral" },
  DESCRIPTIVE: { label: "betimleyici", tone: "neutral" },
};

const dash = "–";
const score = (v: number | null) => (v === null ? dash : signed(v, 2));
const ret = (v: number | null) => (v === null ? dash : `${signed(v, 1)} %`);
const level = (v: number | null) => (v === null ? dash : plain(v, 1));
const dayOf = (iso: string) => iso.split("-").reverse().join(".");

// a p below 0.05 is bold: unlikely by chance in the study's own wording
function P({ p }: { p: number | null }) {
  const text = pValue(p);
  return p !== null && p < SIGNIFICANT ? <b>{text}</b> : <>{text}</>;
}

export function NewsResearchCard({ load = getNewsResearch }: { load?: typeof getNewsResearch }) {
  const [open, setOpen] = useState(false);
  return (
    <Card title={RESEARCH_TITLE} subtitle="Haber tonu ve piyasa korkusu, fiyatın tepe ve diplerinde">
      <div className="stack">
        <p className="market-answer">{RESEARCH_INTRO}</p>
        {open ? (
          <StudyLoader load={load} />
        ) : (
          <div>
            <Button variant="primary" onClick={() => setOpen(true)}>
              Çalışmayı aç
            </Button>
          </div>
        )}
      </div>
    </Card>
  );
}

// mounted only after the click, so the study is requested only then
function StudyLoader({ load }: { load: typeof getNewsResearch }) {
  const study = useAsync(useCallback((signal: AbortSignal) => load({ signal }), [load]));
  if (study.loading && study.data === undefined) return <Spinner layout="block" label="Çalışma yükleniyor…" />;
  if (study.error) return <ErrorBox title="Çalışma yüklenemedi" error={study.error} onRetry={study.reload} />;
  if (!study.data) return <EmptyState title="Çalışma henüz yok" description="Portföy servisinde kayıtlı bir araştırma raporu bulunamadı." />;
  return <NewsResearchBody study={study.data} />;
}

export function NewsResearchBody({ study }: { study: NewsResearch }) {
  return (
    <div className="stack-lg">
      <div className="stack-sm">
        <h3 className="market-h3">{study.title}</h3>
        <p className="market-answer">{study.summary}</p>
        <p className="text-secondary text-sm">
          Veri: {dayOf(study.from)} – {dayOf(study.to)}. Tablolarda kalın p değeri 0,05'ten küçüktür: rastgele günlerle bu kadar uç bir sonuç
          çıkması zordur.
        </p>
      </div>

      {study.assets.map((a) => (
        <AssetSection key={a.asset} a={a} />
      ))}

      <section className="stack-sm">
        <h3 className="market-h3">
          {study.signal.title}{" "}
          <Badge tone={study.signal.worked ? "info" : "warning"} dot>
            {study.signal.worked ? "kısmen" : "tutmadı"}
          </Badge>
        </h3>
        <p>
          <b>{study.signal.verdict}</b>
        </p>
        <ul className="stack-sm">
          {study.signal.text.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
        <ForwardTable assets={study.assets} />
      </section>

      {study.longTerm ? (
        <section className="stack-sm">
          <h3 className="market-h3">Uzun dönem: haftalık tepe ve dip bölgeleri</h3>
          <p className="text-secondary text-sm">{study.longTerm.intro}</p>
          <ul className="stack-sm">
            {study.longTerm.statements.map((s) => {
              const strength = STRENGTH[s.strength] ?? STRENGTH.DESCRIPTIVE;
              return (
                <li key={s.id}>
                  <Badge tone={strength.tone}>{strength.label}</Badge> {s.text}
                </li>
              );
            })}
          </ul>
        </section>
      ) : null}

      <section className="stack-sm">
        <h3 className="market-h3">Yöntem</h3>
        <ul className="stack-sm">
          {study.method.map((m) => (
            <li key={m}>{m}</li>
          ))}
        </ul>
      </section>

      <section className="stack-sm">
        <h3 className="market-h3">Sınırlar</h3>
        <ul className="stack-sm">
          {study.limits.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}

function AssetSection({ a }: { a: ResearchAsset }) {
  return (
    <section className="stack-sm">
      <h3 className="market-h3">{a.name}</h3>
      <p className="text-secondary text-sm">
        Haberler: {a.news} · Korku: {a.gauge} ({a.gaugeNote}) · Tepe/dip: %{plain(a.zigzagPercent, 0)} zigzag · {a.coveredDays} gün (
        {dayOf(a.from)} – {dayOf(a.to)})
      </p>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th scope="col">Günler</th>
              <th scope="col">Sayı</th>
              <th scope="col">Haber skoru</th>
              <th scope="col">p</th>
              <th scope="col">Haber skoru (fiyat haberi hariç)</th>
              <th scope="col">p</th>
              <th scope="col">{a.gauge}</th>
              <th scope="col">p</th>
            </tr>
          </thead>
          <tbody>
            {a.zones.map((z) => (
              <tr key={z.zone}>
                <th scope="row">{ZONE[z.zone]}</th>
                <td>{z.n}</td>
                <td>{score(z.newsScore)}</td>
                <td>
                  <P p={z.newsScoreP} />
                </td>
                <td>{score(z.newsScoreExPrice)}</td>
                <td>
                  <P p={z.newsScoreExPriceP} />
                </td>
                <td>{level(z.fear)}</td>
                <td>
                  <P p={z.fearP} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {a.text.map((t) => (
        <p key={t}>{t}</p>
      ))}
      {a.pivots.length ? (
        <details className="market-details">
          <summary>Tepe ve dipler tek tek ({a.pivots.length})</summary>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th scope="col">Tarih</th>
                  <th scope="col">Tür</th>
                  <th scope="col">Fiyat</th>
                  <th scope="col">Haber skoru</th>
                  <th scope="col">Fiyat haberi hariç</th>
                  <th scope="col">{a.gauge}</th>
                  <th scope="col">Sonraki hareket</th>
                </tr>
              </thead>
              <tbody>
                {a.pivots.map((p) => (
                  <tr key={p.date}>
                    <td>{dayOf(p.date)}</td>
                    <td>{p.zone === "DIP" ? "Dip" : "Tepe"}</td>
                    <td>{plain(p.price, 0)}</td>
                    <td>{score(p.newsScore)}</td>
                    <td>{score(p.newsScoreExPrice)}</td>
                    <td>{level(p.fear)}</td>
                    <td>{ret(p.nextMovePercent)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      ) : null}
    </section>
  );
}

// every day: the last 3 days' news (and fear) against the return of the next days
function ForwardTable({ assets }: { assets: ResearchAsset[] }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th scope="col">Piyasa</th>
            <th scope="col">Sonraki</th>
            <th scope="col">Haber–getiri ilişkisi</th>
            <th scope="col">En kötü haberli %20 gün →</th>
            <th scope="col">En iyi haberli %20 gün →</th>
            <th scope="col">En korkulu %20 gün →</th>
            <th scope="col">En sakin %20 gün →</th>
            <th scope="col">Bütün günler</th>
          </tr>
        </thead>
        <tbody>
          {assets.flatMap((a) =>
            a.forward.map((f) => (
              <tr key={`${a.asset}-${f.horizonDays}`}>
                <th scope="row">{a.name}</th>
                <td>{f.horizonDays} gün</td>
                <td>{score(f.newsCorrelation)}</td>
                <td>{ret(f.worstNewsReturnPercent)}</td>
                <td>{ret(f.bestNewsReturnPercent)}</td>
                <td>{ret(f.mostFearfulReturnPercent)}</td>
                <td>{ret(f.calmestReturnPercent)}</td>
                <td>{ret(f.allDaysReturnPercent)}</td>
              </tr>
            ))
          )}
        </tbody>
      </table>
      <p className="text-secondary text-sm">
        "Kötü haber → al" işe yarasaydı haber–getiri ilişkisi eksi, en kötü haberli günlerden sonraki getiri de bütün günlerden yüksek olurdu.
      </p>
    </div>
  );
}
