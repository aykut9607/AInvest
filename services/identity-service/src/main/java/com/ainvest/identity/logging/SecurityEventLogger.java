package com.ainvest.identity.logging;

import com.ainvest.identity.domain.model.EmailCode;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.stereotype.Component;

// one place that writes authentication events (login, register, token refresh, reset and verification codes -
// success and failure). The fields use Elastic Common Schema names (event.action, event.outcome, user.id ...), and
// with logging.structured.format.file=ecs each event becomes one JSON line that a SIEM can parse and correlate.
// The user is the user number ("user #1042"). Never logged: e-mail addresses (not even masked), passwords, tokens,
// codes.
@Component
public class SecurityEventLogger {

    // separate logger name, so security events can be filtered or routed on their own
    private static final Logger log = LoggerFactory.getLogger("SECURITY");

    public void loginSucceeded(Long userNo) {
        write("user-login", "success", userNo, null);
    }

    // reason stays internal (e.g. unknown-email vs wrong-password): the API answers the same 401 for both,
    // but the difference matters when someone is guessing which e-mail addresses exist
    public void loginFailed(Long userNo, String reason) {
        write("user-login", "failure", userNo, reason);
    }

    public void registered(Long userNo) {
        write("user-register", "success", userNo, null);
    }

    public void registrationRejected(String reason) {
        write("user-register", "failure", null, reason);
    }

    public void refreshSucceeded(Long userNo) {
        write("token-refresh", "success", userNo, null);
    }

    // an unknown refresh token is often an old, already rotated one being replayed - a sign the token was stolen
    public void refreshRejected(String reason) {
        write("token-refresh", "failure", null, reason);
    }

    // reason null = a code was sent; otherwise why nothing was sent (unknown-email, too-many-codes)
    public void codeRequested(Long userNo, EmailCode.Purpose purpose, String reason) {
        write(action(purpose) + "-code", reason == null ? "success" : "failure", userNo, reason);
    }

    public void codeRejected(Long userNo, EmailCode.Purpose purpose, String reason) {
        write(action(purpose), "failure", userNo, reason);
    }

    public void passwordReset(Long userNo) {
        write("password-reset", "success", userNo, null);
    }

    public void emailVerified(Long userNo) {
        write("email-verify", "success", userNo, null);
    }

    private static String action(EmailCode.Purpose purpose) {
        return purpose == EmailCode.Purpose.RESET_PASSWORD ? "password-reset" : "email-verify";
    }

    private void write(String action, String outcome, Long userNo, String reason) {
        // MDC values are added to this log line only (closed again at the end of the try block)
        try (MDC.MDCCloseable category = MDC.putCloseable("event.category", "authentication");
             MDC.MDCCloseable eventAction = MDC.putCloseable("event.action", action);
             MDC.MDCCloseable eventOutcome = MDC.putCloseable("event.outcome", outcome);
             MDC.MDCCloseable user = userNo == null ? null : MDC.putCloseable("user.id", userNo.toString());
             MDC.MDCCloseable eventReason = reason == null ? null : MDC.putCloseable("event.reason", reason)) {

            String message = "Security event: " + action + " " + outcome
                    + (userNo == null ? "" : " for user #" + userNo)
                    + (reason == null ? "" : " (" + reason + ")");
            if ("failure".equals(outcome)) {
                log.warn(message);
            } else {
                log.info(message);
            }
        }
    }
}
