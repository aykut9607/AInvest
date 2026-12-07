package com.ainvest.notification.domain.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "budget_settings")
public class BudgetSettings {

    public static final int DEFAULT_REMINDER_DAYS = 3;

    @Id
    @Column(name = "user_id", length = 100)
    private String userId;

    // null = the profile's planned spread-out spending is the limit
    @Column(name = "monthly_limit", precision = 18, scale = 2)
    private BigDecimal monthlyLimit;

    @Column(name = "reminder_days", nullable = false)
    private int reminderDays = DEFAULT_REMINDER_DAYS;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    protected BudgetSettings() {
    }

    public BudgetSettings(String userId, BigDecimal monthlyLimit, int reminderDays, Instant updatedAt) {
        this.userId = userId;
        this.monthlyLimit = monthlyLimit;
        this.reminderDays = reminderDays;
        this.updatedAt = updatedAt;
    }

    public String getUserId() { return userId; }
    public BigDecimal getMonthlyLimit() { return monthlyLimit; }
    public int getReminderDays() { return reminderDays; }
    public Instant getUpdatedAt() { return updatedAt; }
}
