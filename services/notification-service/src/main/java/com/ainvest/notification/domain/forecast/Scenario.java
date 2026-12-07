package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

// one way the coming months can go. PLAN: the spread-out spending stays at the profile's plan.
// PACE: it continues at the pace of the last 30 days, when that is higher than the plan ("böyle giderse")
public record Scenario(Name name, BigDecimal monthlyVariableSpending, List<CashEvent> events, List<MonthEnd> monthEnds,
                       BigDecimal lowestBalance, LocalDate lowestBalanceDate, Shortfall firstShortfall) {

    public enum Name { PLAN, PACE }

    public boolean hasShortfall() {
        return firstShortfall != null;
    }
}
