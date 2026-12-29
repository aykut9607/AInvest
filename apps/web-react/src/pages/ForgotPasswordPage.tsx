import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { forgotPassword, resetPassword } from "../api/identityApi";
import AuthLayout from "../components/AuthLayout";
import Button from "../components/Button";
import ErrorBox from "../components/ErrorBox";
import Field from "../components/Field";
import Notice from "../components/Notice";
import { ROUTES } from "../lib/routes";
import { PASSWORD_MAX, PASSWORD_MIN, validateEmail, validateNewPassword } from "../lib/validation";
import { tx } from "../lib/i18n";

type Step = "email" | "code" | "done";

// Şifremi unuttum: 1) e-mail -> Identity mails a 6-digit code (same answer whether or not the account exists),
// 2) code + new password -> password changed, every signed-in device is signed out.
export default function ForgotPasswordPage() {
  const [step, setStep] = useState<Step>("email");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [fieldError, setFieldError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [submitting, setSubmitting] = useState(false);

  const run = async (action: () => Promise<void>) => {
    setSubmitting(true);
    setError(null);
    try {
      await action();
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  };

  const sendCode = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const invalid = validateEmail(email);
    setFieldError(invalid);
    if (invalid) return;
    void run(async () => {
      await forgotPassword(email.trim());
      setStep("code");
    });
  };

  const changePassword = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const invalid = !/^\d{6}$/.test(code.trim())
      ? tx("Kod 6 haneli olmalı.")
      : (validateNewPassword(password) ?? (confirm === password ? null : tx("Şifreler aynı değil.")));
    setFieldError(invalid);
    if (invalid) return;
    void run(async () => {
      await resetPassword(email.trim(), code.trim(), password);
      setStep("done");
    });
  };

  return (
    <AuthLayout
      title={tx("Şifremi unuttum")}
      footer={
        <>
          {tx("Şifreni hatırladın mı?")} <Link to={ROUTES.login}>{tx("Giriş yap")}</Link>
        </>
      }
    >
      {step === "email" ? (
        <form className="form" onSubmit={sendCode} noValidate aria-label={tx("Şifre sıfırlama kodu iste")}>
          <p className="muted">{tx("Hesabının e-posta adresini yaz; 6 haneli bir kod gönderelim.")}</p>
          <Field
            label={tx("E-posta")}
            type="email"
            name="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            error={fieldError}
            placeholder={tx("ornek@eposta.com")}
            required
            autoFocus
          />
          <ErrorBox error={error} onRateLimitDone={() => setError(null)} />
          <Button type="submit" variant="primary" block loading={submitting} loadingLabel={tx("Gönderiliyor…")}>
            {tx("Kod gönder")}
          </Button>
        </form>
      ) : null}

      {step === "code" ? (
        <form className="form" onSubmit={changePassword} noValidate aria-label={tx("Yeni şifre belirle")}>
          <Notice tone="info">
            {tx("Bu adrese ait bir hesap varsa")} {email.trim()} {tx("adresine kod gönderdik. Kod 15 dakika geçerli; gelen kutunu ve spam klasörünü kontrol et.")}
          </Notice>
          <Field
            label={tx("Kod")}
            name="code"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            value={code}
            onChange={(e) => setCode(e.target.value)}
            required
            autoFocus
          />
          <Field
            label={tx("Yeni şifre")}
            type="password"
            name="password"
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            hint={tx("{0}–{1} karakter", PASSWORD_MIN, PASSWORD_MAX)}
            maxLength={PASSWORD_MAX}
            required
          />
          <Field
            label={tx("Yeni şifre (tekrar)")}
            type="password"
            name="confirmPassword"
            autoComplete="new-password"
            value={confirm}
            onChange={(e) => setConfirm(e.target.value)}
            error={fieldError}
            maxLength={PASSWORD_MAX}
            required
          />
          <ErrorBox error={error} onRateLimitDone={() => setError(null)} />
          <Button type="submit" variant="primary" block loading={submitting} loadingLabel={tx("Değiştiriliyor…")}>
            {tx("Şifreyi değiştir")}
          </Button>
          <Button type="button" variant="ghost" block disabled={submitting} onClick={() => setStep("email")}>
            {tx("Kodu tekrar gönder")}
          </Button>
        </form>
      ) : null}

      {step === "done" ? (
        <Notice tone="good" title={tx("Şifren değişti")}>
          {tx("Açık oturumların kapatıldı.")} <Link to={ROUTES.login}>{tx("Yeni şifrenle giriş yap")}</Link>.
        </Notice>
      ) : null}
    </AuthLayout>
  );
}
