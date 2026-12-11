package com.ainvest.identity.domain.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import org.hibernate.annotations.Generated;
import org.hibernate.generator.EventType;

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

    // The e-mail address is never stored: only its keyed one-way hash (EmailHasher). Sign-in, "forgot password" and
    // e-mail verification hash what the user types and look the account up by it; the mail goes to the address the
    // user has just typed. Whoever reads the database sees a hash and the user number, never a name.
    // Nullable in the schema only because ddl-auto adds it to tables that already have rows (LegacyEmailMigration
    // fills those); the code always sets it.
    @Column(name = "email_hash", unique = true, length = 64)
    private String emailHash;

    // what people see instead of an e-mail address: "User #1042" in logs and in the admin views.
    // bigserial: Postgres numbers new rows and, when the column is added to an existing table, the old rows too
    @Generated(event = EventType.INSERT)
    @Column(name = "user_no", columnDefinition = "bigserial", unique = true, insertable = false, updatable = false)
    private Long userNo;

    @Column(name = "email_verified")
    private Boolean emailVerified = false;

    @Column(nullable = false)
    private String passwordHash;

    @Column(nullable = false)
    private String role="USER";

    // refresh tokens live in refresh_sessions (one per device). The old refresh_token_hash / refresh_token_expiry
    // columns stay in existing databases (ddl-auto=update never drops a column) but are no longer read or written.

    @Column(nullable = false, updatable = false)
    private Instant createdAt;

    public boolean isEmailVerified() {
        return Boolean.TRUE.equals(emailVerified);
    }
}
