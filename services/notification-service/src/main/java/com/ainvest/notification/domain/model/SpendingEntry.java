package com.ainvest.notification.domain.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

@Entity
@Table(name = "spending_entries")
public class SpendingEntry {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "user_id", nullable = false, length = 100)
    private String userId;

    @Column(nullable = false, precision = 18, scale = 2)
    private BigDecimal amount;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private SpendingCategory category;

    @Column(length = 120)
    private String note;

    @Column(name = "spent_on", nullable = false)
    private LocalDate spentOn;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    protected SpendingEntry() {
    }

    public SpendingEntry(String userId, BigDecimal amount, SpendingCategory category, String note, LocalDate spentOn, Instant createdAt) {
        this.userId = userId;
        this.amount = amount;
        this.category = category;
        this.note = note;
        this.spentOn = spentOn;
        this.createdAt = createdAt;
    }

    public Long getId() { return id; }
    public String getUserId() { return userId; }
    public BigDecimal getAmount() { return amount; }
    public SpendingCategory getCategory() { return category; }
    public String getNote() { return note; }
    public LocalDate getSpentOn() { return spentOn; }
    public Instant getCreatedAt() { return createdAt; }
}
