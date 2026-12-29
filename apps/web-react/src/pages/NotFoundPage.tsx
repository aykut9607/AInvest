import { useEffect } from "react";
import { Link } from "react-router-dom";
import Card from "../components/Card";
import EmptyState from "../components/EmptyState";
import { ROUTES } from "../lib/routes";
import { tx } from "../lib/i18n";

export default function NotFoundPage() {
  useEffect(() => {
    document.title = tx("Sayfa bulunamadı · AInvest");
  }, []);

  return (
    <main className="not-found">
      <Card className="auth-card">
        <EmptyState
          title={tx("Sayfa bulunamadı")}
          description={tx("Aradığın sayfa yok ya da taşınmış olabilir.")}
          action={
            <Link className="btn btn-primary" to={ROUTES.dashboard}>
              {tx("Panele dön")}
            </Link>
          }
        />
      </Card>
    </main>
  );
}
