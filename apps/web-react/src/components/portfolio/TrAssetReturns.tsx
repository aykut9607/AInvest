import { useCallback, useState } from "react";
import { getTrAssetReturns } from "../../api/marketApi";
import { useAsync } from "../../lib/useAsync";
import type { TrAssetReturns as Report, TrAssetRow } from "../../types/market";
import Card from "../Card";
import EmptyState from "../EmptyState";
import ErrorBox from "../ErrorBox";
import SegmentedControl from "../SegmentedControl";
import Spinner from "../Spinner";
import "../market/market.css";

const PERIODS = [1, 3, 5, 10, 20];
const MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];

const times = (v: number) => `×${v.toLocaleString("tr-TR", { maximumFractionDigits: v >= 100 ? 0 : 2, minimumFractionDigits: v >= 100 ? 0 : 2 })}`;
const yearly = (v: number) => `${v < 0 ? "−" : "+"}%${Math.abs(100 * v).toLocaleString("tr-TR", { maximumFractionDigits: 1, minimumFractionDigits: 1 })}`;
// above 1 after inflation = purchasing power grew
const tone = (real: number) => (real >= 1 ? "market-text-good" : "market-text-bad");
const monthName = (asOf: string) => {
  const [y, m] = asOf.split("-").map(Number);
  return `${MONTHS[m - 1]} ${y}`;
};

// advisor, 12 Dec: which assets in Turkey earned the most, in TL and after inflation, over the last N years; the user
// ticks assets to see their equal-weight basket. Informational; every number comes from the Portfolio Service.
export default function TrAssetReturns() {
  const [years, setYears] = useState(5);
  const [chosen, setChosen] = useState<string[]>([]);
  const report = useAsync(useCallback((signal: AbortSignal) => getTrAssetReturns(years, chosen, { signal }), [years, chosen]));

  const toggle = (key: string) => setChosen((list) => (list.includes(key) ? list.filter((k) => k !== key) : [...list, key]));
  const data = report.data;

  return (
    <Card
      title="Türkiye'de hangi varlık ne kazandırdı?"
      subtitle="Bir varlığa konan 1 TL'nin seçtiğin dönemde ne olduğu: TL olarak ve enflasyondan sonra. Varlık seçersen eşit ağırlıklı sepetini de görürsün."
    >
      <div className="stack-lg">
        <SegmentedControl
          legend="Dönem"
          options={PERIODS.map((p) => ({ value: p, label: `Son ${p} yıl` }))}
          value={years}
          onChange={setYears}
        />
        {report.loading && data === undefined ? <Spinner layout="block" label="Getiriler yükleniyor…" /> : null}
        {report.error ? <ErrorBox title="Getiriler yüklenemedi" error={report.error} onRetry={report.reload} /> : null}
        {data === null ? <EmptyState title="Getiri verisi yok" description="Portföy servisinde varlık getirileri henüz hesaplanmamış." /> : null}
        {data ? <ReportView data={data} chosen={chosen} onToggle={toggle} /> : null}
      </div>
    </Card>
  );
}

export function ReportView({ data, chosen, onToggle }: { data: Report; chosen: string[]; onToggle: (key: string) => void }) {
  return (
    <div className="stack-lg">
      <p>
        Dönem: son {data.years} yıl, {monthName(data.asOf)} sonuna kadar. Bu sürede fiyatlar <b>{times(data.inflation)}</b> arttı (TÜİK
        TÜFE). Enflasyondan sonra ×1'in üstü alım gücünün arttığını, altı eridiğini gösterir.
      </p>

      <div>
        <h3>Bir kerede yatırılan 1 TL</h3>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Sıra</th>
                <th>Varlık</th>
                <th className="num">TL olarak</th>
                <th className="num">Enflasyondan sonra</th>
                <th className="num">Yıllık reel</th>
              </tr>
            </thead>
            <tbody>
              {data.lumpSum.map((r, i) => (
                <tr key={r.key}>
                  <td>{i + 1}</td>
                  <AssetCell row={r} checked={chosen.includes(r.key)} onToggle={onToggle} />
                  <td className="num">{times(r.nominal)}</td>
                  <td className={`num ${tone(r.real)}`}>{times(r.real)}</td>
                  <td className={`num ${tone(r.real)}`}>{r.realYearly === undefined ? "–" : yearly(r.realYearly)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3>Her ay düzenli yatıran</h3>
        <p className="market-sub">
          Dönem boyunca her ay sonunda aynı tutarı koyan biri: dönem sonundaki değer ÷ koyduğu para. Farklı zamanlarda giren
          yatırımcıların ortalamasına yakındır.
        </p>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Sıra</th>
                <th>Varlık</th>
                <th className="num">TL olarak</th>
                <th className="num">Enflasyondan sonra</th>
              </tr>
            </thead>
            <tbody>
              {data.monthly.map((r, i) => (
                <tr key={r.key}>
                  <td>{i + 1}</td>
                  <td>{r.name}</td>
                  <td className="num">{times(r.nominal)}</td>
                  <td className={`num ${tone(r.real)}`}>{times(r.real)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {data.basket ? (
        <div>
          <h3>Seçtiğin sepet (eşit ağırlık)</h3>
          <p>
            {data.basket.assets.map((k) => data.lumpSum.find((r) => r.key === k)?.name ?? k).join(", ")}: bir kerede yatırılan 1 TL{" "}
            <b>{times(data.basket.lumpSum.nominal)}</b>, enflasyondan sonra{" "}
            <b className={tone(data.basket.lumpSum.real)}>{times(data.basket.lumpSum.real)}</b>. Her ay düzenli yatıranda{" "}
            <b>{times(data.basket.monthly.nominal)}</b>, enflasyondan sonra{" "}
            <b className={tone(data.basket.monthly.real)}>{times(data.basket.monthly.real)}</b>.
          </p>
        </div>
      ) : (
        <p className="market-sub">Sepetini görmek için ilk tablodan varlık seç.</p>
      )}

      {data.missing.length ? (
        <p className="market-sub">
          Bu dönemde verisi olmayan: {data.missing.map((m) => `${m.name} (veri başlangıcı: ${monthName(m.since)})`).join(", ")}.
        </p>
      ) : null}
      <p className="market-sub">
        Kaynak: {data.sources.map((s) => s.name).join("; ")}. Hisse endekslerinde temettüler dahil değil.
      </p>
    </div>
  );
}

function AssetCell({ row, checked, onToggle }: { row: TrAssetRow; checked: boolean; onToggle: (key: string) => void }) {
  return (
    <td>
      <label>
        <input type="checkbox" checked={checked} onChange={() => onToggle(row.key)} /> {row.name}
      </label>
      <span className="market-sub">{row.note}</span>
    </td>
  );
}
