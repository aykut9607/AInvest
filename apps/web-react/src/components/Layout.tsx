import { useEffect, useState } from "react";
import { Link, Navigate, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { getLatestIq, onIqChanged } from "../api/iqApi";
import { getInbox, onInboxChanged } from "../api/notificationApi";
import { isAdminSession } from "../api/session";
import { useAuth } from "../auth/useAuth";
import { ROUTES } from "../lib/routes";
import Button from "./Button";
import Notice from "./Notice";
import SegmentBadge from "./SegmentBadge";
import type { Segment } from "../types/api";
import "./notifications/notifications.css";
import { tx } from "../lib/i18n";
import LanguageToggle from "./LanguageToggle";

const NAV_ITEMS = [
  { to: ROUTES.dashboard, label: tx("Panel") },
  { to: ROUTES.profile, label: tx("Profil") },
  { to: ROUTES.assistant, label: tx("Asistan") },
  { to: ROUTES.portfolio, label: tx("Portföy") },
  { to: ROUTES.signals, label: tx("Piyasa (4.4)") },
  { to: ROUTES.notifications, label: tx("Bildirimler") },
];

// the admin account has no profile, score or warnings of its own: it sees the user table and the 4.4 page only
const ADMIN_NAV_ITEMS = [
  { to: ROUTES.admin, label: tx("Panel") },
  { to: ROUTES.signals, label: tx("Piyasa (4.4)") },
];
const ADMIN_PATHS: string[] = [...ADMIN_NAV_ITEMS.map((item) => item.to), ROUTES.verifyEmail];

// unread warnings of the Notification Service, for the menu badge; 0 when the service cannot be reached
function useUnreadCount(pathname: string, enabled: boolean): number {
  const [count, setCount] = useState(0);
  const [version, setVersion] = useState(0);
  useEffect(() => onInboxChanged(() => setVersion((value) => value + 1)), []);
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    getInbox(true, 1, { signal: controller.signal }).then(
      (inbox) => setCount(inbox.unreadCount),
      () => {
        if (!controller.signal.aborted) setCount(0);
      }
    );
    return () => controller.abort();
  }, [pathname, version, enabled]);
  return enabled ? count : 0;
}

// the latest Financial IQ for the header chip (advisor, 12 Dec: "IQ ekranda sabit kalsın"); re-read on every page
// change and after a recalculation that stays on the page (a spending taken off the cash). undefined = not loaded / unreachable,
// null = nothing calculated yet.
function useHeaderIq(pathname: string, enabled: boolean): { score: number; segment: Segment } | null | undefined {
  const [iq, setIq] = useState<{ score: number; segment: Segment } | null | undefined>(undefined);
  const [version, setVersion] = useState(0);
  useEffect(() => onIqChanged(() => setVersion((value) => value + 1)), []);
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    getLatestIq({ signal: controller.signal }).then(
      (result) => setIq(result ? { score: result.score, segment: result.segment } : null),
      () => {
        if (!controller.signal.aborted) setIq(undefined);
      }
    );
    return () => controller.abort();
  }, [pathname, version, enabled]);
  return enabled ? iq : undefined;
}

function IqChip({ iq }: { iq: { score: number; segment: Segment } | null | undefined }) {
  if (iq === undefined) return null;
  if (iq === null) {
    return (
      <Link to={ROUTES.profile} className="iq-chip" data-testid="iq-chip">
        {tx("IQ: hesapla")}
      </Link>
    );
  }
  return (
    <Link to={ROUTES.dashboard} className="iq-chip" data-testid="iq-chip" aria-label={tx("Finansal IQ {0}", iq.score)}>
      IQ <strong>{iq.score}</strong> <SegmentBadge segment={iq.segment} />
    </Link>
  );
}

function NavItems({ onNavigate, unread, admin }: { onNavigate?: () => void; unread: number; admin: boolean }) {
  return (
    <ul>
      {(admin ? ADMIN_NAV_ITEMS : NAV_ITEMS).map((item) => (
        <li key={item.to}>
          <NavLink to={item.to} onClick={onNavigate}>
            {item.label}
            {item.to === ROUTES.notifications && unread > 0 ? (
              <span className="nav-count" data-testid="nav-unread">
                {unread > 99 ? "99+" : unread}
                <span className="visually-hidden"> {tx("okunmamış")}</span>
              </span>
            ) : null}
          </NavLink>
        </li>
      ))}
    </ul>
  );
}

// An unverified account is reminded, not stopped (the verification page itself comes once, right after
// registration). "Sonra" hides the reminder until the tab is closed; "Doğrula" mails a fresh code and opens the page.
const REMINDER_DISMISSED_KEY = "ainvest.verifyReminderDismissed";

function readDismissed(): boolean {
  try {
    return sessionStorage.getItem(REMINDER_DISMISSED_KEY) === "1";
  } catch {
    return false;
  }
}

function VerifyReminder() {
  const navigate = useNavigate();
  const [dismissed, setDismissed] = useState(readDismissed);
  if (dismissed) return null;
  const dismiss = () => {
    try {
      sessionStorage.setItem(REMINDER_DISMISSED_KEY, "1");
    } catch {
      // storage blocked: hidden until the next reload only
    }
    setDismissed(true);
  };
  return (
    <div className="verify-reminder" data-testid="verify-reminder">
      <Notice tone="warning" title={tx("E-posta adresin doğrulanmadı")}>
        {tx("Doğrularsan şifreni unuttuğunda sıfırlama kodu sana ulaşır.")}{" "}
        <Button variant="secondary" size="sm" onClick={() => navigate(ROUTES.verifyEmail, { state: { sendCode: true } })}>
          {tx("Doğrula")}
        </Button>{" "}
        <Button variant="ghost" size="sm" onClick={dismiss}>
          {tx("Sonra")}
        </Button>
      </Notice>
    </div>
  );
}

// shell of every signed-in page: header (brand, navigation, e-mail, Çıkış), main content, footer
export default function Layout() {
  const { session, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const [menuPath, setMenuPath] = useState(location.pathname);
  const admin = isAdminSession(session);
  const unread = useUnreadCount(location.pathname, !admin);
  const headerIq = useHeaderIq(location.pathname, !admin);

  // close the phone menu after navigating (state adjusted during render, no effect needed)
  if (menuPath !== location.pathname) {
    setMenuPath(location.pathname);
    setMenuOpen(false);
  }

  const handleLogout = () => {
    // leave the protected area first, so the guard does not remember this page for the next sign-in
    navigate(ROUTES.login, { replace: true });
    logout();
  };

  // an admin who opens /panel, /profil ... (old link, sign-in redirect) lands on the user table
  if (admin && !ADMIN_PATHS.includes(location.pathname)) {
    return <Navigate to={ROUTES.admin} replace />;
  }

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main">
        {tx("İçeriğe geç")}
      </a>
      <header className="app-header">
        <div className="app-header-inner">
          <Link to={admin ? ROUTES.admin : ROUTES.dashboard} className="brand" aria-label={tx("AInvest ana sayfa")}>
            <span className="brand-mark" aria-hidden="true">
              AI
            </span>
            AInvest
          </Link>
          <nav className="app-nav" aria-label={tx("Ana menü")}>
            <NavItems unread={unread} admin={admin} />
          </nav>
          <div className="app-user">
            <IqChip iq={headerIq} />
            <span className="app-user-email" title={session?.email}>
              {session?.email}
            </span>
            <LanguageToggle className="app-user-language" />
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              {tx("Çıkış")}
            </Button>
            <Button
              variant="secondary"
              size="sm"
              className="menu-toggle"
              aria-expanded={menuOpen}
              aria-controls="mobile-menu"
              onClick={() => setMenuOpen((open) => !open)}
            >
              {menuOpen ? tx("Kapat") : tx("Menü")}
            </Button>
          </div>
        </div>
        {menuOpen ? (
          <nav id="mobile-menu" className="app-nav-mobile" aria-label={tx("Ana menü (mobil)")}>
            <NavItems unread={unread} admin={admin} onNavigate={() => setMenuOpen(false)} />
            <div className="app-nav-mobile-foot">
              {session?.email ? <p className="app-nav-mobile-email">{session.email}</p> : null}
              <LanguageToggle />
            </div>
          </nav>
        ) : null}
      </header>
      <main id="main" className="app-main" tabIndex={-1}>
        {!admin && session?.emailVerified === false && location.pathname !== ROUTES.verifyEmail ? <VerifyReminder /> : null}
        <Outlet />
      </main>
    </div>
  );
}
