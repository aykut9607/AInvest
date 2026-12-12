package com.ainvest.identity.domain.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

// A 6-digit code sent by e-mail, for a password reset or for verifying the address. Only the code's hash is stored.
// Rows are kept after use (used_at) so the number of codes asked for in the last hour can be counted.
@Getter
@Setter
@Entity
@Table(name = "email_codes", indexes = @Index(name = "ix_email_codes_user_purpose", columnList = "user_id, purpose, created_at"))
public class EmailCode {

    public enum Purpose { RESET_PASSWORD, VERIFY_EMAIL }

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private Purpose purpose;

    @Column(name = "code_hash", nullable = false, length = 64)
    private String codeHash;

    @Column(nullable = false)
    private int attempts;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "expires_at", nullable = false)
    private Instant expiresAt;

    // set when the code was used, replaced by a newer one or burnt by too many wrong tries
    @Column(name = "used_at")
    private Instant usedAt;
}
