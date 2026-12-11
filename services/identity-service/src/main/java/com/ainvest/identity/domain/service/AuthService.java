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
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Instant;
import java.util.Base64;
import java.util.List;

@Service
public class AuthService {

    // signed-in devices per user; a new sign-in beyond this ends the oldest session
    static final int MAX_SESSIONS_PER_USER = 10;

    private final UserRepository userRepository;
    private final RefreshSessionRepository sessionRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;
    private final SecurityEventLogger securityEvents;
    private final EmailHasher emailHasher;
    private final EmailCodeService emailCodes;

    @Value("${jwt.refresh-token-expiration-ms}")
    private long refreshTokenExpirationMs;

    public AuthService(UserRepository userRepository, RefreshSessionRepository sessionRepository,
                       PasswordEncoder passwordEncoder, JwtService jwtService, SecurityEventLogger securityEvents,
                       EmailHasher emailHasher, EmailCodeService emailCodes) {
        this.userRepository = userRepository;
        this.sessionRepository = sessionRepository;
        this.passwordEncoder = passwordEncoder;
        this.jwtService = jwtService;
        this.securityEvents = securityEvents;
        this.emailHasher = emailHasher;
        this.emailCodes = emailCodes;
    }

    @Transactional
    public AuthResponse register(RegisterRequest request) {
        String emailHash = emailHasher.hash(request.email());
        if (userRepository.findByEmailHash(emailHash).isPresent()) {
            securityEvents.registrationRejected("email-already-registered");
            throw new EmailAlreadyExistsException(request.email());
        }

        User user = new User();
        user.setEmailHash(emailHash);
        user.setEmailVerified(false);
        user.setPasswordHash(passwordEncoder.encode(request.password()));
        user.setCreatedAt(Instant.now());
        // saveAndFlush: the INSERT runs now, so the user number Postgres gives is read back
        user = userRepository.saveAndFlush(user);
        securityEvents.registered(user.getUserNo());
        // the account works at once; the code mail asks the user to confirm the address
        emailCodes.sendVerification(user, request.email());

        return tokensFor(user, request.email());
    }

    @Transactional
    public AuthResponse login(LoginRequest request) {
        User user = userRepository.findByEmailHash(emailHasher.hash(request.email())).orElse(null);
        if (user == null) {
            securityEvents.loginFailed(null, "unknown-email");
            throw new InvalidCredentialsException();
        }

        if (!passwordEncoder.matches(request.password(), user.getPasswordHash())) {
            securityEvents.loginFailed(user.getUserNo(), "wrong-password");
            throw new InvalidCredentialsException();
        }

        // a new session next to the user's other devices; it does not end them
        securityEvents.loginSucceeded(user.getUserNo());
        return tokensFor(user, request.email());
    }

    @Transactional
    public AuthResponse refresh(RefreshRequest request) {
        String incomingHash = hashToken(request.refreshToken());

        RefreshSession session = sessionRepository.findByTokenHash(incomingHash).orElse(null);
        // rotation: the token is removed before a new one is issued. Two refreshes racing with the same token both
        // find the row, but only one DELETE removes it; the other is treated as a reused token
        if (session == null || sessionRepository.deleteByTokenHash(incomingHash) == 0) {
            securityEvents.refreshRejected("unknown-or-already-rotated-token");
            throw new InvalidRefreshTokenException();
        }

        if (Instant.now().isAfter(session.getExpiresAt())) {
            securityEvents.refreshRejected("expired-token");
            throw new InvalidRefreshTokenException();
        }

        User user = session.getUser();
        securityEvents.refreshSucceeded(user.getUserNo());
        // the address is not stored, so a refreshed token has no email claim (clients keep the one they have)
        return tokensFor(user, null);
    }

    // email: what the user typed at sign-in, given back in their own token for display; null leaves the claim out
    private AuthResponse tokensFor(User user, String email) {
        String rawRefreshToken = openSession(user);
        String accessToken = jwtService.generateAccessToken(user.getId(), email == null ? null : EmailHasher.normalize(email), user.getRole());
        return new AuthResponse(accessToken, rawRefreshToken, user.isEmailVerified());
    }

    // returns the raw token instead of keeping it in a field: this service is a singleton shared by all
    // requests, so a field would let two concurrent logins swap each other's refresh tokens
    private String openSession(User user) {
        Instant now = Instant.now();
        sessionRepository.deleteExpired(user.getId(), now);
        List<RefreshSession> open = sessionRepository.findByUserIdOrderByCreatedAtDesc(user.getId());
        if (open.size() >= MAX_SESSIONS_PER_USER) {
            sessionRepository.deleteAll(open.subList(MAX_SESSIONS_PER_USER - 1, open.size()));
        }

        String rawRefreshToken = generateRawRefreshToken();
        RefreshSession session = new RefreshSession();
        session.setUser(user);
        session.setTokenHash(hashToken(rawRefreshToken));
        session.setCreatedAt(now);
        session.setExpiresAt(now.plusMillis(refreshTokenExpirationMs));
        sessionRepository.save(session);
        return rawRefreshToken;
    }

    private String generateRawRefreshToken() {
        SecureRandom secureRandom = new SecureRandom();
        byte[] randomBytes = new byte[32];
        secureRandom.nextBytes(randomBytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(randomBytes);
    }

    private String hashToken(String rawToken) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(rawToken.getBytes(StandardCharsets.UTF_8));
            return Base64.getEncoder().encodeToString(hash);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 not available", e);
        }
    }
}
