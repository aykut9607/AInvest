package com.ainvest.notification.api.dto;

import com.ainvest.notification.domain.model.BudgetSettings;

import java.math.BigDecimal;

public record SettingsResponse(BigDecimal monthlyLimit, int reminderDays) {

    public static SettingsResponse from(BudgetSettings s) {
        return new SettingsResponse(s.getMonthlyLimit(), s.getReminderDays());
    }
}
