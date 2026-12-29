import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { resendVerification, verifyEmail } from "../api/identityApi";
import { getSession, setSession } from "../api/session";
import { useAuth } from "../auth/useAuth";
import Button from "../components/Button";
import Card from "../components/Card";
import ErrorBox from "../components/ErrorBox";
import Field from "../components/Field";
import Notice from "../components/Notice";
import PageHeader from "../components/PageHeader";
import { ROUTES } from "../lib/routes";
import { tx } from "../lib/i18n";

// navigation state from the reminder on the other pages: the code mailed at registration has expired by then
export interface VerifyEmailState {
  sendCode?: boolean;
}

// shown right after registration: Identity mailed a 6-digit code to the address. Skipping is allowed; a verified
// address is what makes "şifremi unuttum" reach the right person. Later sign-ins are not stopped here: the pages
// show a reminder that sends a fresh code and opens this page.
export default function VerifyEmailPage() {
  const { session } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const sendCode = (location.state as VerifyEmailState | null)?.sendCode === true;
  const email = session?.email ?? "";
  const [code, setCode] = useState("");
  const [fieldError, setFieldError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [resent, setResent] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  // StrictMode runs effects twice in development; one mail is enough
  const codeRequested = useRef(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const invalid = /^\d{6}$/.test(code.trim()) ? null : tx("Kod 6 haneli olmalı.");
    setFieldError(invalid);
    if (invalid) return;
    setSubmitting(true);
    setError(null);
    try {
      await verifyEmail(email, code.trim());
      // the reminder goes away at once; the next token refresh brings the same answer from Identity
      const current = getSession();
      if (current) setSession({ ...current, emailVerified: true });
      navigate(ROUTES.profile, { replace: true });
    } catch (err) {
      setError(err);
      setSubmitting(false);
    }
  };

  const resend = async () => {
    setError(null);
    try {
      await resendVerification(email);
      setResent(true);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (!sendCode || !email || codeRequested.current) return;
    codeRequested.current = true;
    resendVerification(email).then(
      () => setResent(true),
      (err: unknown) => setError(err)
    );
  }, [sendCode, email]);

  return (
    <>
      <PageHeader
        title={tx("E-postanı doğrula")}
        description={tx("{0} adresine 6 haneli bir kod {1} (15 dakika geçerli).", email, sendCode && !resent ? tx("gönderiyoruz") : tx("gönderdik"))}
      />
      <Card>
        <form className="form" onSubmit={submit} noValidate aria-label={tx("E-posta doğrulama")}>
          <Field
            label={tx("Kod")}
            name="code"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            value={code}
            onChange={(e) => setCode(e.target.value)}
            error={fieldError}
            required
            autoFocus
          />
          {resent ? <Notice tone="good">{tx("Yeni kod gönderildi.")}</Notice> : null}
          <ErrorBox error={error} onRateLimitDone={() => setError(null)} />
          <Button type="submit" variant="primary" loading={submitting} loadingLabel={tx("Doğrulanıyor…")}>
            {tx("Doğrula")}
          </Button>{" "}
          <Button type="button" variant="ghost" disabled={submitting} onClick={() => void resend()}>
            {tx("Kodu tekrar gönder")}
          </Button>
        </form>
        <p className="muted">
          {tx("Kod gelmediyse spam klasörüne bak.")} <Link to={ROUTES.profile}>{tx("Şimdilik geç")}</Link>
        </p>
      </Card>
    </>
  );
}
