package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;

// what the Finance profile says, at the moment it was last saved (profileUpdatedAt): the cash is the cash of that
// moment, and the forecast rolls it forward from there
public record FinanceSnapshot(
        BigDecimal monthlyIncome,
        Integer incomeDay,
        BigDecimal cash,
        Instant profileUpdatedAt,
        BigDecimal monthlyExpenses,
        BigDecimal monthlyDebtPayment,
        List<ScheduledPayment> payments) {

    public FinanceSnapshot {
        payments = payments == null ? List.of() : List.copyOf(payments);
    }

    public List<ScheduledPayment> datedPayments() {
        return payments.stream().filter(ScheduledPayment::hasDueDay).toList();
    }
}
