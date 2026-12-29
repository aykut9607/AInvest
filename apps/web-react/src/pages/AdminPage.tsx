import { useCallback, useEffect, useState } from "react";
import { getAdminStats, getAdminUsers } from "../api/adminApi";
import { isAbortError } from "../api/http";
import Button from "../components/Button";
import Card from "../components/Card";
import ErrorBox from "../components/ErrorBox";
import Notice from "../components/Notice";
import PageHeader from "../components/PageHeader";
import SegmentBadge from "../components/SegmentBadge";
import Spinner from "../components/Spinner";
import { formatDate, formatMoney } from "../lib/format";
import type { Segment } from "../types/api";
import type { AdminStats, AdminUsersPage } from "../types/admin";
import { tx } from "../lib/i18n";

// one IQ cell: score + segment, date on hover; "—" when that calculation does not exist
function IqCell({ score, segment, at }: { score: number | null; segment: Segment | null; at: string | null }) {
  if (score == null || !segment) return <span className="muted">—</span>;
  return (
    <span title={at ? formatDate(at) : undefined}>
      {score} <SegmentBadge segment={segment} />
    </span>
  );
}

function change(now: number, before: number | null, label: string) {
  if (before == null) return null;
  const diff = now - before;
  return (
    <div className="muted admin-change">
      {label}: {diff > 0 ? "+" : ""}
      {diff}
    </div>
  );
}

const PAGE_SIZE = 50;

// Admin panel: read-only overview of every account's financial profile and latest IQ score. Users are shown as
// user01, user02 ... (sign-up order); nothing here adds, changes or deletes a user.
export default function AdminPage() {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [data, setData] = useState<AdminUsersPage | null>(null);
  const [page, setPage] = useState(0);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);
  const [reload, setReload] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    Promise.all([getAdminStats({ signal: controller.signal }), getAdminUsers(page, PAGE_SIZE, { signal: controller.signal })])
      .then(([s, u]) => {
        setStats(s);
        setData(u);
        setError(null);
      })
      .catch((err: unknown) => {
        if (!isAbortError(err)) setError(err);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [page, reload]);

  // loading starts in the handlers, not in the effect (no synchronous setState inside an effect)
  const load = useCallback((next: number) => {
    setLoading(true);
    setPage(next);
    setReload((value) => value + 1);
  }, []);
  const retry = useCallback(() => load(page), [load, page]);
  const lastPage = data ? Math.max(0, Math.ceil(data.totalUsers / PAGE_SIZE) - 1) : 0;

  return (
    <>
      <PageHeader
        title={tx("Yönetim paneli")}
        description={tx("Kullanıcıların finansal profili ve son Financial IQ skoru. Yalnız görüntüleme; e-posta adresleri saklanmadığı için kullanıcılar numarayla gösterilir.")}
      />

      <ErrorBox error={error} title={tx("Veriler yüklenemedi")} onRetry={retry} />

      {stats ? (
        <div className="admin-stats" data-testid="admin-stats">
          <Card tone="muted" as="div" title={String(stats.totalUsers)} subtitle={tx("Toplam kullanıcı")} />
          <Card tone="muted" as="div" title={String(stats.verifiedUsers)} subtitle={tx("E-postası doğrulanmış")} />
          <Card tone="muted" as="div" title={String(stats.registeredLast7Days)} subtitle={tx("Son 7 günde kayıt")} />
          <Card tone="muted" as="div" title={String(stats.admins)} subtitle={tx("Yönetici")} />
        </div>
      ) : null}

      {data && !data.financeAvailable ? (
        <Notice tone="warning">{tx("Profil servisi yanıt vermiyor; finans ve IQ sütunları boş.")}</Notice>
      ) : null}
      {data && data.financeAvailable && !data.iqAvailable ? (
        <Notice tone="warning">{tx("Financial IQ servisi yanıt vermiyor; IQ sütunu boş.")}</Notice>
      ) : null}

      {loading && !data ? <Spinner label={tx("Kullanıcılar yükleniyor…")} /> : null}

      {data ? (
        <Card title={tx("Kullanıcılar")} subtitle={tx("En yeni kayıt en üstte")}>
          <div className="table-wrap">
            <table className="table admin-table" data-testid="admin-table">
              <thead>
                <tr>
                  <th scope="col">{tx("Kullanıcı")}</th>
                  <th scope="col">{tx("Kayıt")}</th>
                  <th scope="col">{tx("Doğrulandı")}</th>
                  <th scope="col">{tx("Aylık gelir")}</th>
                  <th scope="col">{tx("Aylık gider")}</th>
                  <th scope="col">{tx("Borç taksidi")}</th>
                  <th scope="col">{tx("Toplam borç")}</th>
                  <th scope="col">{tx("Nakit")}</th>
                  <th scope="col">{tx("Yatırım")}</th>
                  <th scope="col">{tx("İlk IQ")}</th>
                  <th scope="col">{tx("Önceki IQ")}</th>
                  <th scope="col">{tx("Son IQ")}</th>
                </tr>
              </thead>
              <tbody>
                {data.users.map((user) => (
                  <tr key={user.userNo}>
                    <th scope="row">
                      {user.label}
                      {user.role === "ADMIN" ? tx(" (yönetici)") : ""}
                    </th>
                    <td>{formatDate(user.createdAt)}</td>
                    <td>{user.emailVerified ? tx("Evet") : tx("Hayır")}</td>
                    {user.finance ? (
                      <>
                        <td>{formatMoney(user.finance.monthlyIncome)}</td>
                        <td>{formatMoney(user.finance.monthlyExpenses)}</td>
                        <td>{formatMoney(user.finance.monthlyDebtPayment)}</td>
                        <td>{formatMoney(user.finance.totalDebt)}</td>
                        <td>{formatMoney(user.finance.cashReserve)}</td>
                        <td>{formatMoney(user.finance.investmentAmount)}</td>
                      </>
                    ) : (
                      <td colSpan={6} className="muted">
                        {tx("Profil yok")}
                      </td>
                    )}
                    <td>
                      <IqCell
                        score={user.iq?.firstScore ?? null}
                        segment={user.iq?.firstSegment ?? null}
                        at={user.iq?.firstCalculatedAt ?? null}
                      />
                    </td>
                    <td>
                      {/* with two calculations the previous one is the first one: shown once, under İlk IQ */}
                      {user.iq && user.iq.calculations > 2 ? (
                        <IqCell score={user.iq.previousScore} segment={user.iq.previousSegment} at={user.iq.previousCalculatedAt} />
                      ) : (
                        <span className="muted">—</span>
                      )}
                    </td>
                    <td>
                      {user.iq ? (
                        <>
                          <IqCell score={user.iq.score} segment={user.iq.segment} at={user.iq.calculatedAt} />
                          {change(user.iq.score, user.iq.firstScore, tx("ilkten"))}
                          {user.iq.calculations > 2 ? change(user.iq.score, user.iq.previousScore, tx("öncekinden")) : null}
                          <div className="muted admin-change">{user.iq.calculations} {tx("hesaplama")}</div>
                        </>
                      ) : (
                        <span className="muted">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {lastPage > 0 ? (
            <div className="admin-pager">
              <Button variant="secondary" size="sm" disabled={page === 0 || loading} onClick={() => load(page - 1)}>
                {tx("Önceki")}
              </Button>
              <span>
                {tx("Sayfa")} {page + 1} / {lastPage + 1}
              </span>
              <Button
                variant="secondary"
                size="sm"
                disabled={page >= lastPage || loading}
                onClick={() => load(page + 1)}
              >
                {tx("Sonraki")}
              </Button>
            </div>
          ) : null}
        </Card>
      ) : null}
    </>
  );
}
