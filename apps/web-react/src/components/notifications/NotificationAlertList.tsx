import type { NotificationSeverity } from "../../types/notification";
import SeverityBadge from "../SeverityBadge";
import "./notifications.css";

export interface ShownAlert {
  key: string;
  severity: NotificationSeverity;
  title: string;
  message: string;
  // small grey line under the message (e.g. when it arrived)
  meta?: string;
  unread?: boolean;
}

// warnings of the Notification Service: badge (KRİTİK / UYARI / BİLGİ), title, the service's own sentence
export default function NotificationAlertList({ alerts, label }: { alerts: ShownAlert[]; label: string }) {
  return (
    <ul className="notif-list" aria-label={label}>
      {alerts.map((alert) => (
        <li key={alert.key} className="notif-item" data-severity={alert.severity} data-unread={alert.unread ? "true" : undefined}>
          <SeverityBadge severity={alert.severity} />
          <div className="notif-body">
            <p className="notif-title">{alert.title}</p>
            <p>{alert.message}</p>
            {alert.meta ? <p className="notif-meta">{alert.meta}</p> : null}
          </div>
        </li>
      ))}
    </ul>
  );
}
