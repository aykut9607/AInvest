import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { resendVerification, verifyEmail } from "../api/identityApi";
import { useAuth } from "../auth/useAuth";
import Button from "../components/Button";
import Card from "../components/Card";
import ErrorBox from "../components/ErrorBox";
import Field from "../components/Field";
import Notice from "../components/Notice";
import PageHeader from "../components/PageHeader";
import { ROUTES } from "../lib/routes";

// shown right after registration: Identity mailed a 6-digit code to the address. Skipping is allowed; a verified
// address is what makes "şifremi unuttum" reach the right person.
export default function VerifyEmailPage() {
  const { session } = useAuth();
  const navigate = useNavigate();
  const email = session?.email ?? "";
  const [code, setCode] = useState("");
  const [fieldError, setFieldError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [resent, setResent] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const invalid = /^\d{6}$/.test(code.trim()) ? null : "Kod 6 haneli olmalı.";
    setFieldError(invalid);
    if (invalid) return;
    setSubmitting(true);
    setError(null);
    try {
      await verifyEmail(email, code.trim());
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

  return (
    <>
      <PageHeader title="E-postanı doğrula" description={`${email} adresine 6 haneli bir kod gönderdik (15 dakika geçerli).`} />
      <Card>
        <form className="form" onSubmit={submit} noValidate aria-label="E-posta doğrulama">
          <Field
            label="Kod"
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
          {resent ? <Notice tone="good">Yeni kod gönderildi.</Notice> : null}
          <ErrorBox error={error} onRateLimitDone={() => setError(null)} />
          <Button type="submit" variant="primary" loading={submitting} loadingLabel="Doğrulanıyor…">
            Doğrula
          </Button>{" "}
          <Button type="button" variant="ghost" disabled={submitting} onClick={() => void resend()}>
            Kodu tekrar gönder
          </Button>
        </form>
        <p className="muted">
          Kod gelmediyse spam klasörüne bak. <Link to={ROUTES.profile}>Şimdilik geç</Link>
        </p>
      </Card>
    </>
  );
}
