package com.ainvest.identity.domain.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

// one signed-in device (web, phone, a script): each keeps its own refresh token, so signing in on one device
// does not end the session on another. Only the SHA-256 of the token is stored.
@Getter
@Setter
@Entity
@Table(name = "refresh_sessions", indexes = @Index(name = "ix_refresh_sessions_user", columnList = "user_id, created_at"))
public class RefreshSession {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Column(name = "token_hash", nullable = false, unique = true)
    private String tokenHash;

    @Column(name = "expires_at", nullable = false)
    private Instant expiresAt;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;
}
