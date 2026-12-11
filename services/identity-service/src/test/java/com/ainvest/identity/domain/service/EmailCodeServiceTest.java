package com.ainvest.identity.domain.service;

import com.ainvest.identity.domain.model.EmailCode;
import com.ainvest.identity.domain.model.User;
import com.ainvest.identity.exception.InvalidCodeException;
import com.ainvest.identity.infrastructure.mail.CodeMailer;
import com.ainvest.identity.infrastructure.repository.EmailCodeRepository;
import com.ainvest.identity.infrastructure.repository.RefreshSessionRepository;
import com.ainvest.identity.infrastructure.repository.UserRepository;
import com.ainvest.identity.logging.SecurityEventLogger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.util.ReflectionTestUtils;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

// the repositories are mocked; the code is read back from the mail the (mocked) mailer was given
class EmailCodeServiceTest {

    private static final String EMAIL = "user@ainvest.dev";
    private static final EmailHasher HASHER = new EmailHasher("test-only-email-hash-key-that-is-at-least-32-bytes");

    private final PasswordEncoder passwordEncoder = new BCryptPasswordEncoder();
    private final List<EmailCode> rows = new ArrayList<>();
    private RefreshSessionRepository sessions;
    private CodeMailer mailer;
    private SecurityEventLogger securityEvents;
    private EmailCodeService service;
    private User user;

    @BeforeEach
    void setUp() {
        user = new User();
        user.setId(UUID.randomUUID());
        ReflectionTestUtils.setField(user, "userNo", 5L);
        user.setEmailHash(HASHER.hash(EMAIL));
        user.setPasswordHash(passwordEncoder.encode("OldSecret123"));
        user.setEmailVerified(false);

        UserRepository users = mock(UserRepository.class);
        when(users.findByEmailHash(anyString())).thenAnswer(i ->
                user.getEmailHash().equals(i.getArgument(0)) ? Optional.of(user) : Optional.empty());

        EmailCodeRepository codes = mock(EmailCodeRepository.class);
        when(codes.save(any(EmailCode.class))).thenAnswer(i -> {
            EmailCode row = i.getArgument(0);
            if (!rows.contains(row)) rows.add(row);
            return row;
        });
        when(codes.countByUserIdAndPurposeAndCreatedAtAfter(any(), any(), any())).thenAnswer(i -> rows.stream()
                .filter(r -> r.getPurpose() == i.getArgument(1) && r.getCreatedAt().isAfter(i.getArgument(2)))
                .count());
        when(codes.findFirstByUserIdAndPurposeAndUsedAtIsNullOrderByCreatedAtDesc(any(), any())).thenAnswer(i -> rows.stream()
                .filter(r -> r.getPurpose() == i.getArgument(1) && r.getUsedAt() == null)
                .max(Comparator.comparing(EmailCode::getCreatedAt)));
        when(codes.closeOpen(any(), any(), any())).thenAnswer(i -> {
            rows.stream().filter(r -> r.getPurpose() == i.getArgument(1) && r.getUsedAt() == null)
                    .forEach(r -> r.setUsedAt(i.getArgument(2)));
            return 0;
        });

        sessions = mock(RefreshSessionRepository.class);
        mailer = mock(CodeMailer.class);
        securityEvents = mock(SecurityEventLogger.class);
        service = new EmailCodeService(users, codes, sessions, HASHER, passwordEncoder, mailer, securityEvents);
    }

    private String lastMailedCode() {
        ArgumentCaptor<String> body = ArgumentCaptor.forClass(String.class);
        verify(mailer, atLeastOnce()).send(eq(EMAIL), anyString(), body.capture());
        Matcher m = Pattern.compile("\\b(\\d{6})\\b").matcher(body.getValue());
        assertTrue(m.find());
        return m.group(1);
    }

    @Test
    void forgotPassword_MailsASixDigitCode_ToTheTypedAddress_AndStoresOnlyItsHash() {
        service.requestPasswordReset(" User@AInvest.dev ");

        String code = lastMailedCode();
        assertEquals(1, rows.size());
        assertNotEquals(code, rows.getFirst().getCodeHash());
        assertEquals(64, rows.getFirst().getCodeHash().length());
    }

    @Test
    void forgotPassword_ForAnUnknownAddress_SendsNothing() {
        service.requestPasswordReset("nobody@ainvest.dev");

        verifyNoInteractions(mailer);
        verify(securityEvents).codeRequested(null, EmailCode.Purpose.RESET_PASSWORD, "unknown-email");
    }

    @Test
    void resetPassword_WithTheRightCode_ChangesThePassword_VerifiesTheAddress_AndEndsAllSessions() {
        service.requestPasswordReset(EMAIL);

        service.resetPassword(EMAIL, " " + lastMailedCode() + " ", "NewSecret123");

        assertTrue(passwordEncoder.matches("NewSecret123", user.getPasswordHash()));
        assertTrue(user.isEmailVerified());
        verify(sessions).deleteAllForUser(user.getId());
        verify(securityEvents).passwordReset(5L);
    }

    @Test
    void code_WorksOnlyOnce() {
        service.requestPasswordReset(EMAIL);
        String code = lastMailedCode();
        service.resetPassword(EMAIL, code, "NewSecret123");

        assertThrows(InvalidCodeException.class, () -> service.resetPassword(EMAIL, code, "Another123"));
    }

    @Test
    void wrongCodes_AreCounted_AndTheFifthBurnsTheCode() {
        service.requestPasswordReset(EMAIL);
        String code = lastMailedCode();
        String wrong = code.equals("000000") ? "111111" : "000000";

        for (int i = 0; i < EmailCodeService.MAX_ATTEMPTS; i++) {
            assertThrows(InvalidCodeException.class, () -> service.resetPassword(EMAIL, wrong, "NewSecret123"));
        }

        assertEquals(EmailCodeService.MAX_ATTEMPTS, rows.getFirst().getAttempts());
        // even the right code is refused now
        assertThrows(InvalidCodeException.class, () -> service.resetPassword(EMAIL, code, "NewSecret123"));
        assertTrue(passwordEncoder.matches("OldSecret123", user.getPasswordHash()));
    }

    @Test
    void expiredCode_IsRefused() {
        service.requestPasswordReset(EMAIL);
        String code = lastMailedCode();
        rows.getFirst().setExpiresAt(Instant.now().minusSeconds(1));

        assertThrows(InvalidCodeException.class, () -> service.resetPassword(EMAIL, code, "NewSecret123"));
        verify(securityEvents).codeRejected(5L, EmailCode.Purpose.RESET_PASSWORD, "expired-code");
    }

    @Test
    void aNewCode_ReplacesTheOlderOne() {
        service.requestPasswordReset(EMAIL);
        String first = lastMailedCode();
        service.requestPasswordReset(EMAIL);
        String second = lastMailedCode();

        if (!first.equals(second)) {
            assertThrows(InvalidCodeException.class, () -> service.resetPassword(EMAIL, first, "NewSecret123"));
        }
        assertDoesNotThrow(() -> service.resetPassword(EMAIL, second, "NewSecret123"));
    }

    @Test
    void atMostThreeCodesAnHour() {
        for (int i = 0; i < EmailCodeService.MAX_CODES_PER_HOUR + 2; i++) {
            service.requestPasswordReset(EMAIL);
        }

        verify(mailer, times(EmailCodeService.MAX_CODES_PER_HOUR)).send(anyString(), anyString(), anyString());
        verify(securityEvents, times(2)).codeRequested(5L, EmailCode.Purpose.RESET_PASSWORD, "too-many-codes");
    }

    @Test
    void verifyEmail_WithTheRightCode_MarksTheAddressVerified() {
        service.sendVerification(user, EMAIL);

        service.verifyEmail(EMAIL, lastMailedCode());

        assertTrue(user.isEmailVerified());
        verify(securityEvents).emailVerified(5L);
    }

    @Test
    void resetCode_CannotVerifyTheAddress() {
        service.requestPasswordReset(EMAIL);

        assertThrows(InvalidCodeException.class, () -> service.verifyEmail(EMAIL, lastMailedCode()));
        assertFalse(user.isEmailVerified());
    }

    @Test
    void resendVerification_ForAVerifiedAddress_SendsNothing() {
        user.setEmailVerified(true);

        service.resendVerification(EMAIL);

        verifyNoInteractions(mailer);
    }
}
