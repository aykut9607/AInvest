package com.ainvest.identity.domain.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Getter
@Setter
@Entity
@Table(name ="users")

public class User {
    @Id
    @GeneratedValue(strategy= GenerationType.UUID)
    private UUID id;

    @Column (unique = true,nullable = false)
    private String email;

    @Column(nullable = false)
    private String passwordHash;

    @Column(nullable = false)
    private String role="USER";

    // refresh tokens live in refresh_sessions (one per device). The old refresh_token_hash / refresh_token_expiry
    // columns stay in existing databases (ddl-auto=update never drops a column) but are no longer read or written.

    @Column(nullable = false, updatable = false)
    private Instant createdAt;
}
