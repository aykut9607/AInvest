package com.ainvest.identity.domain.service;

import com.ainvest.identity.domain.model.EmailCode;
import com.ainvest.identity.domain.model.User;
import com.ainvest.identity.exception.InvalidCodeException;
import com.ainvest.identity.infrastructure.mail.CodeMailer;
import com.ainvest.identity.infrastructure.repository.EmailCodeRepository;
import com.ainvest.identity.infrastructure.repository.RefreshSessionRepository;
import com.ainvest.identity.infrastructure.repository.UserRepository;
import com.ainvest.identity.logging.SecurityEventLogger;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.HexFormat;

// "Forgot password" and e-mail verification with a 6-digit code sent by e-mail.
// The address is never read from the database (it is not there): the user types it, we find the account by its hash
// and send the code to the address that was typed. Answers never tell whether an address has an account.
@Service
public class EmailCodeService {

    static final Duration CODE_LIFETIME = Duration.ofMinutes(15);
    static final int MAX_ATTEMPTS = 5;
    // codes per account and purpose in one hour; beyond that the request is answered the same but nothing is sent
    static final int MAX_CODES_PER_HOUR = 3;

    private static final SecureRandom RANDOM = new SecureRandom();

    private final UserRepository users;
    private final EmailCodeRepository codes;
    private final RefreshSessionRepository sessions;
    private final EmailHasher emailHasher;
    private final PasswordEncoder passwordEncoder;
    private final CodeMailer mailer;
    private final SecurityEventLogger securityEvents;

    public EmailCodeService(UserRepository users, EmailCodeRepository codes, RefreshSessionRepository sessions,
                            EmailHasher emailHasher, PasswordEncoder passwordEncoder, CodeMailer mailer,
                            SecurityEventLogger securityEvents) {
        this.users = users;
        this.codes = codes;
        this.sessions = sessions;
        this.emailHasher = emailHasher;
        this.passwordEncoder = passwordEncoder;
        this.mailer = mailer;
        this.securityEvents = securityEvents;
    }

    @Transactional
    public void requestPasswordReset(String email) {
        User user = users.findByEmailHash(emailHasher.hash(email)).orElse(null);
        if (user == null) {
            securityEvents.codeRequested(null, EmailCode.Purpose.RESET_PASSWORD, "unknown-email");
            return;
        }
        sendCode(user, email, EmailCode.Purpose.RESET_PASSWORD);
    }

    // noRollbackFor: a wrong code still has to count as an attempt
    @Transactional(noRollbackFor = InvalidCodeException.class)
    public void resetPassword(String email, String code, String newPassword) {
        User user = users.findByEmailHash(emailHasher.hash(email)).orElse(null);
        if (user == null) {
            securityEvents.codeRejected(null, EmailCode.Purpose.RESET_PASSWORD, "unknown-email");
            throw new InvalidCodeException();
        }
        consume(user, EmailCode.Purpose.RESET_PASSWORD, code);
        user.setPasswordHash(passwordEncoder.encode(newPassword));
        // the code came to this address, so the address is proven as well
        user.setEmailVerified(true);
        users.save(user);
        sessions.deleteAllForUser(user.getId());
        securityEvents.passwordReset(user.getUserNo());
    }

    // called right after registration
    @Transactional
    public void sendVerification(User user, String email) {
        sendCode(user, email, EmailCode.Purpose.VERIFY_EMAIL);
    }

    @Transactional
    public void resendVerification(String email) {
        User user = users.findByEmailHash(emailHasher.hash(email)).orElse(null);
        if (user == null || user.isEmailVerified()) {
            return;
        }
        sendCode(user, email, EmailCode.Purpose.VERIFY_EMAIL);
    }

    @Transactional(noRollbackFor = InvalidCodeException.class)
    public void verifyEmail(String email, String code) {
        User user = users.findByEmailHash(emailHasher.hash(email)).orElse(null);
        if (user == null) {
            securityEvents.codeRejected(null, EmailCode.Purpose.VERIFY_EMAIL, "unknown-email");
            throw new InvalidCodeException();
        }
        if (user.isEmailVerified()) {
            return;
        }
        consume(user, EmailCode.Purpose.VERIFY_EMAIL, code);
        user.setEmailVerified(true);
        users.save(user);
        securityEvents.emailVerified(user.getUserNo());
    }

    private void sendCode(User user, String email, EmailCode.Purpose purpose) {
        Instant now = Instant.now();
        if (codes.countByUserIdAndPurposeAndCreatedAtAfter(user.getId(), purpose, now.minus(Duration.ofHours(1))) >= MAX_CODES_PER_HOUR) {
            securityEvents.codeRequested(user.getUserNo(), purpose, "too-many-codes");
            return;
        }
        codes.closeOpen(user.getId(), purpose, now);

        String code = String.format("%06d", RANDOM.nextInt(1_000_000));
        EmailCode row = new EmailCode();
        row.setUser(user);
        row.setPurpose(purpose);
        row.setCodeHash(hashCode(user, code));
        row.setCreatedAt(now);
        row.setExpiresAt(now.plus(CODE_LIFETIME));
        codes.save(row);

        mailer.send(EmailHasher.normalize(email), subject(purpose), body(purpose, code));
        securityEvents.codeRequested(user.getUserNo(), purpose, null);
    }

    private void consume(User user, EmailCode.Purpose purpose, String code) {
        EmailCode row = codes.findFirstByUserIdAndPurposeAndUsedAtIsNullOrderByCreatedAtDesc(user.getId(), purpose).orElse(null);
        Instant now = Instant.now();
        if (row == null) {
            securityEvents.codeRejected(user.getUserNo(), purpose, "no-open-code");
            throw new InvalidCodeException();
        }
        if (now.isAfter(row.getExpiresAt())) {
            row.setUsedAt(now);
            codes.save(row);
            securityEvents.codeRejected(user.getUserNo(), purpose, "expired-code");
            throw new InvalidCodeException();
        }
        byte[] expected = row.getCodeHash().getBytes(StandardCharsets.UTF_8);
        byte[] given = hashCode(user, code == null ? "" : code.trim()).getBytes(StandardCharsets.UTF_8);
        if (!MessageDigest.isEqual(expected, given)) {
            row.setAttempts(row.getAttempts() + 1);
            if (row.getAttempts() >= MAX_ATTEMPTS) {
                row.setUsedAt(now);
            }
            codes.save(row);
            securityEvents.codeRejected(user.getUserNo(), purpose, "wrong-code");
            throw new InvalidCodeException();
        }
        row.setUsedAt(now);
        codes.save(row);
    }

    // the user id goes into the hash, so equal codes of two users never give equal hashes
    private static String hashCode(User user, String code) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest((user.getId() + ":" + code).getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 not available", e);
        }
    }

    private static String subject(EmailCode.Purpose purpose) {
        return purpose == EmailCode.Purpose.RESET_PASSWORD ? "AInvest şifre sıfırlama kodun" : "AInvest e-posta doğrulama kodun";
    }

    private static String body(EmailCode.Purpose purpose, String code) {
        String what = purpose == EmailCode.Purpose.RESET_PASSWORD ? "Şifreni sıfırlamak" : "E-posta adresini doğrulamak";
        return "Merhaba,\n\n"
                + what + " için kodun: " + code + "\n\n"
                + "Kod " + CODE_LIFETIME.toMinutes() + " dakika geçerli ve bir kez kullanılabilir.\n"
                + "Bu isteği sen yapmadıysan bu e-postayı yok sayabilirsin; hesabında bir şey değişmez.\n\n"
                + "AInvest\n"
                + "(E-posta adresin bizde açık olarak saklanmaz; yalnızca geri çevrilemeyen bir özeti tutulur.)\n";
    }
}
