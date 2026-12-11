package com.ainvest.identity.domain.service;

import com.ainvest.identity.api.dto.AuthResponse;
import com.ainvest.identity.api.dto.LoginRequest;
import com.ainvest.identity.api.dto.RefreshRequest;
import com.ainvest.identity.api.dto.RegisterRequest;
import com.ainvest.identity.config.JwtService;
import com.ainvest.identity.domain.model.RefreshSession;
import com.ainvest.identity.domain.model.User;
import com.ainvest.identity.exception.EmailAlreadyExistsException;
import com.ainvest.identity.exception.InvalidCredentialsException;
import com.ainvest.identity.exception.InvalidRefreshTokenException;
import com.ainvest.identity.infrastructure.repository.RefreshSessionRepository;
import com.ainvest.identity.infrastructure.repository.UserRepository;
import com.ainvest.identity.logging.SecurityEventLogger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.test.util.ReflectionTestUtils;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

// plain unit tests: the repositories are mocked, so no database is needed
class AuthServiceTest {

    private static final EmailHasher HASHER = new EmailHasher("test-only-email-hash-key-that-is-at-least-32-bytes");

    private UserRepository userRepository;
    private SecurityEventLogger securityEvents;
    private EmailCodeService emailCodes;
    private AuthService authService;

    // the single "row" the mocked user repository knows about, and the refresh_sessions "table"
    private User storedUser;
    private final List<RefreshSession> sessions = new ArrayList<>();

    @BeforeEach
    void setUp() {
        userRepository = mock(UserRepository.class);
        RefreshSessionRepository sessionRepository = mock(RefreshSessionRepository.class);

        JwtService jwtService = new JwtService();
        ReflectionTestUtils.setField(jwtService, "secret", "test-only-secret-key-that-is-long-enough-for-hs512-signing-1234567890");
        ReflectionTestUtils.setField(jwtService, "accessTokenExpirationMs", 900_000L);

        securityEvents = mock(SecurityEventLogger.class);
        emailCodes = mock(EmailCodeService.class);
        authService = new AuthService(userRepository, sessionRepository, new BCryptPasswordEncoder(), jwtService, securityEvents,
                HASHER, emailCodes);
        ReflectionTestUtils.setField(authService, "refreshTokenExpirationMs", 604_800_000L);

        // saveAndFlush() plays the database: assigns an id and a user number and remembers the user
        when(userRepository.saveAndFlush(any(User.class))).thenAnswer(invocation -> {
            User user = invocation.getArgument(0);
            if (user.getId() == null) user.setId(UUID.randomUUID());
            ReflectionTestUtils.setField(user, "userNo", 1L);
            storedUser = user;
            return user;
        });
        when(userRepository.findByEmailHash(anyString())).thenAnswer(invocation ->
                storedUser != null && storedUser.getEmailHash().equals(invocation.getArgument(0))
                        ? Optional.of(storedUser) : Optional.empty());

        when(sessionRepository.save(any(RefreshSession.class))).thenAnswer(invocation -> {
            RefreshSession session = invocation.getArgument(0);
            session.setId(UUID.randomUUID());
            sessions.add(session);
            return session;
        });
        when(sessionRepository.findByTokenHash(anyString())).thenAnswer(invocation ->
                sessions.stream().filter(s -> s.getTokenHash().equals(invocation.getArgument(0))).findFirst());
        when(sessionRepository.deleteByTokenHash(anyString())).thenAnswer(invocation -> {
            int before = sessions.size();
            sessions.removeIf(s -> s.getTokenHash().equals(invocation.getArgument(0)));
            return before - sessions.size();
        });
        when(sessionRepository.deleteExpired(any(), any())).thenAnswer(invocation -> {
            int before = sessions.size();
            Instant now = invocation.getArgument(1);
            sessions.removeIf(s -> s.getUser().getId().equals(invocation.getArgument(0)) && s.getExpiresAt().isBefore(now));
            return before - sessions.size();
        });
        when(sessionRepository.findByUserIdOrderByCreatedAtDesc(any())).thenAnswer(invocation -> sessions.stream()
                .filter(s -> s.getUser().getId().equals(invocation.getArgument(0)))
                .sorted(Comparator.comparing(RefreshSession::getCreatedAt).reversed())
                .toList());
        doAnswer(invocation -> {
            Collection<RefreshSession> ended = invocation.getArgument(0);
            sessions.removeAll(List.copyOf(ended));
            return null;
        }).when(sessionRepository).deleteAll(any());
    }

    @Test
    void register_ReturnsTheRefreshTokenWhoseHashIsStored() {
        AuthResponse response = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));

        assertNotNull(response.accessToken());
        // the returned token must be the one saved for this user, so refreshing with it works
        assertDoesNotThrow(() -> authService.refresh(new RefreshRequest(response.refreshToken())));
    }

    @Test
    void register_StoresHashNotRawToken() {
        AuthResponse response = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));

        assertEquals(1, sessions.size());
        assertNotEquals(response.refreshToken(), sessions.get(0).getTokenHash());
        assertNotEquals("Secret123", storedUser.getPasswordHash());
    }

    @Test
    void register_WithExistingEmail_Throws() {
        authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));

        assertThrows(EmailAlreadyExistsException.class,
                () -> authService.register(new RegisterRequest("a@ainvest.dev", "Other123")));
    }

    @Test
    void login_WithWrongPassword_Throws() {
        authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));

        assertThrows(InvalidCredentialsException.class,
                () -> authService.login(new LoginRequest("a@ainvest.dev", "wrong")));
    }

    @Test
    void login_OnASecondDevice_KeepsTheFirstDevicesSession() {
        AuthResponse web = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));
        AuthResponse phone = authService.login(new LoginRequest("a@ainvest.dev", "Secret123"));

        assertNotEquals(web.refreshToken(), phone.refreshToken());
        // signing in on the phone used to end the web session (one token per user); now both keep working
        assertDoesNotThrow(() -> authService.refresh(new RefreshRequest(web.refreshToken())));
        assertDoesNotThrow(() -> authService.refresh(new RefreshRequest(phone.refreshToken())));
    }

    @Test
    void login_BeyondTheSessionLimit_EndsTheOldestSession() {
        AuthResponse first = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));
        sessions.get(0).setCreatedAt(Instant.now().minusSeconds(60));
        for (int i = 1; i < AuthService.MAX_SESSIONS_PER_USER; i++) {
            authService.login(new LoginRequest("a@ainvest.dev", "Secret123"));
        }
        assertEquals(AuthService.MAX_SESSIONS_PER_USER, sessions.size());

        AuthResponse newest = authService.login(new LoginRequest("a@ainvest.dev", "Secret123"));

        assertEquals(AuthService.MAX_SESSIONS_PER_USER, sessions.size());
        assertThrows(InvalidRefreshTokenException.class, () -> authService.refresh(new RefreshRequest(first.refreshToken())));
        assertDoesNotThrow(() -> authService.refresh(new RefreshRequest(newest.refreshToken())));
    }

    @Test
    void refresh_WithAnExpiredSession_IsRejectedAndTheSessionRemoved() {
        AuthResponse registered = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));
        sessions.get(0).setExpiresAt(Instant.now().minusSeconds(1));

        assertThrows(InvalidRefreshTokenException.class,
                () -> authService.refresh(new RefreshRequest(registered.refreshToken())));
        assertTrue(sessions.isEmpty());
        verify(securityEvents).refreshRejected("expired-token");
    }

    @Test
    void refresh_RotatesTheToken_SoReusingItFails() {
        AuthResponse registered = authService.register(new RegisterRequest("a@ainvest.dev", "Secret123"));

        AuthResponse refreshed = authService.refresh(new RefreshRequest(registered.refreshToken()));

        assertNotEquals(registered.refreshToken(), refreshed.refreshToken());
        assertThrows(InvalidRefreshTokenException.class,
                () -> authService.refresh(new RefreshRequest(registered.refreshToken())));
    }

    // --- security events: each outcome is reported once, with the reason that a SIEM rule can use ---

    @Test
    void login_Success_IsReported() {
        authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));

        authService.login(new LoginRequest("user@ainvest.dev", "Secret123"));

        verify(securityEvents).loginSucceeded(1L);
    }

    @Test
    void login_WrongPassword_IsReportedAsFailure_WithoutThePassword() {
        authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));

        assertThrows(InvalidCredentialsException.class,
                () -> authService.login(new LoginRequest("user@ainvest.dev", "Wrong-Guess-1")));

        verify(securityEvents).loginFailed(1L, "wrong-password");
        verify(securityEvents, never()).loginSucceeded(any());
    }

    @Test
    void login_UnknownEmail_IsReportedWithItsOwnReason() {
        assertThrows(InvalidCredentialsException.class,
                () -> authService.login(new LoginRequest("nobody@ainvest.dev", "Whatever1")));

        verify(securityEvents).loginFailed(null, "unknown-email");
    }

    @Test
    void refresh_ReusingARotatedToken_IsReportedAsRejected() {
        AuthResponse registered = authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));
        authService.refresh(new RefreshRequest(registered.refreshToken()));

        assertThrows(InvalidRefreshTokenException.class,
                () -> authService.refresh(new RefreshRequest(registered.refreshToken())));

        verify(securityEvents).refreshSucceeded(1L);
        verify(securityEvents).refreshRejected("unknown-or-already-rotated-token");
    }

    @Test
    void register_DuplicateEmail_IsReportedAsRejected() {
        authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));

        assertThrows(EmailAlreadyExistsException.class,
                () -> authService.register(new RegisterRequest("user@ainvest.dev", "Another123")));

        verify(securityEvents).registered(1L);
        verify(securityEvents).registrationRejected("email-already-registered");
    }

    // --- the e-mail address itself is never stored ---

    @Test
    void register_StoresOnlyTheHashOfTheAddress_AndSendsAVerificationCode() {
        AuthResponse response = authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));

        assertEquals(HASHER.hash("user@ainvest.dev"), storedUser.getEmailHash());
        assertEquals(64, storedUser.getEmailHash().length());
        assertFalse(storedUser.isEmailVerified());
        assertFalse(response.emailVerified());
        verify(emailCodes).sendVerification(storedUser, "user@ainvest.dev");
    }

    @Test
    void login_FindsTheUser_WhateverTheCaseAndSpacesOfTheTypedAddress() {
        authService.register(new RegisterRequest("user@ainvest.dev", "Secret123"));

        assertDoesNotThrow(() -> authService.login(new LoginRequest(" User@AInvest.dev ", "Secret123")));
    }
}
