package com.ainvest.notification.domain.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.time.Instant;

// a user the service has seen; the daily job evaluates all of them
@Entity
@Table(name = "watched_users")
public class WatchedUser {

    @Id
    @Column(name = "user_id", length = 100)
    private String userId;

    @Column(name = "first_seen_at", nullable = false, insertable = false, updatable = false)
    private Instant firstSeenAt;

    protected WatchedUser() {
    }

    public String getUserId() { return userId; }
    public Instant getFirstSeenAt() { return firstSeenAt; }
}
