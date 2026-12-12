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
      ? "Kod 6 haneli olmalı."
      : (validateNewPassword(password) ?? (confirm === password ? null : "Şifreler aynı değil."));
    setFieldError(invalid);
    if (invalid) return;
    void run(async () => {
      await resetPassword(email.trim(), code.trim(), password);
      setStep("done");
    });
  };

  return (
    <AuthLayout
      title="Şifremi unuttum"
      footer={
        <>
          Şifreni hatırladın mı? <Link to={ROUTES.login}>Giriş yap</Link>
        </>
      }
    >
      {step === "email" ? (
        <form className="form" onSubmit={sendCode} noValidate aria-label="Şifre sıfırlama kodu iste">
          <p className="muted">Hesabının e-posta adresini yaz; 6 haneli bir kod gönderelim.</p>
          <Field
            label="E-posta"
            type="email"
            name="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            error={fieldError}
            placeholder="ornek@eposta.com"
            required
            autoFocus
          />
          <ErrorBox error={error} onRateLimitDone={() => setError(null)} />
          <Button type="submit" variant="primary" block loading={submitting} loadingLabel="Gönderiliyor…">
            Kod gönder
          </Button>
        </form>
      ) : null}

      {step === "code" ? (
        <form className="form" onSubmit={changePassword} noValidate aria-label="Yeni şifre belirle">
          <Notice tone="info">
            Bu adrese ait bir hesap varsa {email.trim()} adresine kod gönderdik. Kod 15 dakika geçerli; gelen kutunu ve
            spam klasörünü kontrol et.
          </Notice>
          <Field
            label="Kod"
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
            label="Yeni şifre"
            type="password"
            name="password"
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            hint={`${PASSWORD_MIN}–${PASSWORD_MAX} karakter`}
            maxLength={PASSWORD_MAX}
            required
          />
          <Field
            label="Yeni şifre (tekrar)"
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
          <Button type="submit" variant="primary" block loading={submitting} loadingLabel="Değiştiriliyor…">
            Şifreyi değiştir
          </Button>
          <Button type="button" variant="ghost" block disabled={submitting} onClick={() => setStep("email")}>
            Kodu tekrar gönder
          </Button>
        </form>
      ) : null}

      {step === "done" ? (
        <Notice tone="good" title="Şifren değişti">
          Açık oturumların kapatıldı. <Link to={ROUTES.login}>Yeni şifrenle giriş yap</Link>.
        </Notice>
      ) : null}
    </AuthLayout>
  );
}
