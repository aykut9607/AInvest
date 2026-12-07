package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.LocalDate;

// the result of ForecastEngine: today's estimated cash and the two scenarios for the coming months.
// fixedMonthly = payments with a due day; plannedVariableMonthly = the rest of the profile's monthly outflow
// (expenses + installments), spread over the days of the month
public record Forecast(
        LocalDate today,
        LocalDate horizonEnd,
        LocalDate cashAsOf,
        BigDecimal profileCash,
        BigDecimal cashNow,
        BigDecimal monthlyIncome,
        Integer incomeDay,
        BigDecimal fixedMonthly,
        BigDecimal plannedVariableMonthly,
        BigDecimal spendingLast30Days,
        BigDecimal spendingSinceProfile,
        Scenario plan,
        Scenario pace) {

    public BigDecimal monthlyOutflow() {
        return fixedMonthly.add(plannedVariableMonthly);
    }

    // true when the recorded pace is above the plan: the PACE scenario is then the "böyle giderse" warning
    public boolean overspending() {
        return pace.monthlyVariableSpending().compareTo(plan.monthlyVariableSpending()) > 0;
    }
}
