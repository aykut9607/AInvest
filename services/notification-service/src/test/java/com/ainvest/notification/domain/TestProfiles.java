package com.ainvest.notification.domain;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.ScheduledPayment;
import com.ainvest.notification.domain.forecast.Spending;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.List;

// small builders for the engine tests; every amount is a whole number so the expected values can be worked out by hand
public final class TestProfiles {

    public static final ZoneId ISTANBUL = ZoneId.of("Europe/Istanbul");

    private TestProfiles() {
    }

    public static BigDecimal tl(String amount) {
        return new BigDecimal(amount);
    }

    public static ScheduledPayment payment(String category, String amount, Integer dueDay) {
        return new ScheduledPayment(category, null, tl(amount), dueDay);
    }

    public static ScheduledPayment named(String category, String name, String amount, Integer dueDay) {
        return new ScheduledPayment(category, name, tl(amount), dueDay);
    }

    // a Turkish local time as an instant (profile saved / spending entered at that moment)
    public static Instant at(LocalDate day, int hour) {
        return LocalDateTime.of(day, java.time.LocalTime.of(hour, 0)).atZone(ISTANBUL).toInstant();
    }

    // monthlyExpenses and monthlyDebtPayment are derived like Finance Profile does: CREDIT items -> installments
    public static FinanceSnapshot profile(String income, Integer incomeDay, String cash, Instant savedAt, List<ScheduledPayment> payments) {
        BigDecimal credit = payments.stream().filter(p -> "CREDIT".equals(p.category()))
                .map(ScheduledPayment::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
        BigDecimal expenses = payments.stream().filter(p -> !"CREDIT".equals(p.category()))
                .map(ScheduledPayment::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
        return new FinanceSnapshot(tl(income), incomeDay, tl(cash), savedAt, expenses, credit, payments);
    }

    public static Spending spending(long id, LocalDate day, String amount, Instant enteredAt) {
        return new Spending(id, day, tl(amount), null, enteredAt);
    }
}
