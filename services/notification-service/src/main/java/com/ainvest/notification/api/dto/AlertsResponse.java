package com.ainvest.notification.api.dto;

import com.ainvest.notification.domain.alert.Alert;
import com.ainvest.notification.domain.service.Evaluation;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

// GET .../alerts: the current warnings (most urgent first) and the numbers they come from.
// newCount = how many of them were not in the inbox before this call
public record AlertsResponse(
        LocalDate today,
        LocalDate cashAsOf,
        BigDecimal cashNow,
        BigDecimal monthlyIncome,
        Integer incomeDay,
        BigDecimal fixedMonthly,
        BigDecimal plannedMonthlySpending,
        BigDecimal spendingLast30Days,
        BigDecimal monthSpent,
        BigDecimal monthlyLimit,
        String limitSource,
        int newCount,
        List<Alert> alerts) {

    public static AlertsResponse from(Evaluation e) {
        var f = e.forecast();
        return new AlertsResponse(f.today(), f.cashAsOf(), f.cashNow(), f.monthlyIncome(), f.incomeDay(), f.fixedMonthly(),
                f.plannedVariableMonthly(), f.spendingLast30Days(), e.monthSpent(), e.monthlyLimit(), e.limitSource(),
                e.newAlerts().size(), e.alerts());
    }
}
