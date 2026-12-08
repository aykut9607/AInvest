package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Instant;
import java.time.LocalDate;
import java.time.YearMonth;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;

/**
 * Day-by-day cash forecast. Pure and deterministic: no clock, no database, no HTTP; every number here is computed
 * by code (the AI only puts it into words).
 *
 * <p>1. Cash now: the profile's cash at the moment it was saved, rolled forward to today: + salaries, - fixed payments
 * due since then, - the spread-out spending since then (the recorded spending, but at least the plan's share of
 * those days: someone who does not record everything still spends).
 *
 * <p>2. The coming months, day by day: salary on the income day (spread over the days when the day is unknown),
 * spread-out spending every day, each fixed payment on its due day. The first payment the balance can't cover is
 * the shortfall. Two scenarios: PLAN (spending as planned) and PACE (at the last 30 days' pace when that is higher).
 */
public class ForecastEngine {

    private static final int RATE_SCALE = 8;
    private static final int PACE_WINDOW_DAYS = 30;

    private final ZoneId zone;

    public ForecastEngine(ZoneId zone) {
        this.zone = zone;
    }

    public Forecast forecast(FinanceSnapshot profile, List<Spending> spendings, LocalDate today, int horizonMonths) {
        List<ScheduledPayment> dated = profile.datedPayments();
        BigDecimal fixedMonthly = sum(dated.stream().map(ScheduledPayment::amount).toList());
        // everything in the monthly outflow that has no due day is spread over the month
        //example lets say expenses 24500 + installments 5500 = 30000 and rent 15000 + loan 4000 have due days
        //-> 11000 a month is spent a little every day (groceries, fuel...)
        BigDecimal outflow = nz(profile.monthlyExpenses()).add(nz(profile.monthlyDebtPayment()));
        BigDecimal plannedVariable = outflow.subtract(fixedMonthly).max(BigDecimal.ZERO);

        // 1. roll the saved cash forward to today
        LocalDate asOf = profile.profileUpdatedAt() == null ? today : profile.profileUpdatedAt().atZone(zone).toLocalDate();
        if (asOf.isAfter(today)) {
            asOf = today;
        }
        BigDecimal cash = nz(profile.cash());
        BigDecimal plannedSinceProfile = BigDecimal.ZERO;
        // the day the profile was saved is already in its cash: start from the next day
        for (LocalDate day = asOf.plusDays(1); !day.isAfter(today); day = day.plusDays(1)) {
            cash = cash.add(incomeOn(profile, day));
            for (ScheduledPayment payment : dueOn(dated, day)) {
                cash = cash.subtract(payment.amount());
            }
            plannedSinceProfile = plannedSinceProfile.add(dailyShare(plannedVariable, day));
        }
        BigDecimal recordedSinceProfile = sum(spendings.stream()
                .filter(s -> enteredAfter(s, profile.profileUpdatedAt()) && !s.date().isAfter(today))
                .map(Spending::amount).toList());
        BigDecimal cashNow = cash.subtract(recordedSinceProfile.max(plannedSinceProfile));

        // 2. the coming months
        BigDecimal last30 = sum(spendings.stream()
                .filter(s -> !s.date().isAfter(today) && s.date().isAfter(today.minusDays(PACE_WINDOW_DAYS)))
                .map(Spending::amount).toList());
        LocalDate horizonEnd = today.plusMonths(horizonMonths);
        Scenario plan = simulate(Scenario.Name.PLAN, plannedVariable, profile, dated, cashNow, today, horizonEnd);
        Scenario pace = simulate(Scenario.Name.PACE, plannedVariable.max(last30), profile, dated, cashNow, today, horizonEnd);

        return new Forecast(today, horizonEnd, asOf, money(nz(profile.cash())), money(cashNow), money(nz(profile.monthlyIncome())),
                profile.incomeDay(), money(fixedMonthly), money(plannedVariable), money(last30), money(recordedSinceProfile),
                plan, pace);
    }

    private Scenario simulate(Scenario.Name name, BigDecimal monthlyVariable, FinanceSnapshot profile,
                              List<ScheduledPayment> dated, BigDecimal start, LocalDate today, LocalDate end) {
        BigDecimal balance = start;
        BigDecimal lowest = start;
        LocalDate lowestDate = today;
        Shortfall shortfall = null;
        List<CashEvent> events = new ArrayList<>();
        List<MonthEnd> monthEnds = new ArrayList<>();

        for (LocalDate day = today.plusDays(1); !day.isAfter(end); day = day.plusDays(1)) {
            // order within a day: the salary arrives, the day's spending goes, then the payments
            BigDecimal income = incomeOn(profile, day);
            if (income.signum() > 0 && profile.incomeDay() != null) {
                events.add(new CashEvent(day, CashEvent.Kind.INCOME, "Maaş", null, money(income), money(balance), money(balance.add(income))));
            }
            balance = balance.add(income).subtract(dailyShare(monthlyVariable, day));

            for (ScheduledPayment payment : dueOn(dated, day)) {
                BigDecimal before = balance;
                if (shortfall == null && before.compareTo(payment.amount()) < 0) {
                    shortfall = new Shortfall(day, Shortfall.Kind.PAYMENT, payment.label(), payment.category(),
                            money(payment.amount()), money(before), money(payment.amount().subtract(before.max(BigDecimal.ZERO))));
                }
                balance = balance.subtract(payment.amount());
                events.add(new CashEvent(day, CashEvent.Kind.PAYMENT, payment.label(), payment.category(),
                        money(payment.amount()), money(before), money(balance)));
            }
            if (shortfall == null && balance.signum() < 0) {
                shortfall = new Shortfall(day, Shortfall.Kind.CASH_OUT, "Nakit", null, money(BigDecimal.ZERO),
                        money(balance), money(balance.negate()));
            }
            if (balance.compareTo(lowest) < 0) {
                lowest = balance;
                lowestDate = day;
            }
            if (day.equals(YearMonth.from(day).atEndOfMonth()) || day.equals(end)) {
                monthEnds.add(new MonthEnd(day, money(balance)));
            }
        }
        return new Scenario(name, money(monthlyVariable), List.copyOf(events), List.copyOf(monthEnds),
                money(lowest), lowestDate, shortfall);
    }

    // the salary of a day: all of it on the income day, or a daily share when the day is unknown
    static BigDecimal incomeOn(FinanceSnapshot profile, LocalDate day) {
        BigDecimal income = nz(profile.monthlyIncome());
        if (profile.incomeDay() == null) {
            return dailyShare(income, day);
        }
        return day.getDayOfMonth() == effectiveDay(profile.incomeDay(), day) ? income : BigDecimal.ZERO;
    }

    static List<ScheduledPayment> dueOn(List<ScheduledPayment> dated, LocalDate day) {
        return dated.stream().filter(p -> day.getDayOfMonth() == effectiveDay(p.dueDay(), day)).toList();
    }

    // day 31 (or 29, 30) in a shorter month falls on its last day: rent due "on the 31st" is paid on 28 February
    public static int effectiveDay(int dayOfMonth, LocalDate inMonth) {
        return Math.min(dayOfMonth, inMonth.lengthOfMonth());
    }

    //example lets say 9300 a month in a 31-day month -> 300 a day
    static BigDecimal dailyShare(BigDecimal monthly, LocalDate day) {
        return monthly.divide(BigDecimal.valueOf(day.lengthOfMonth()), RATE_SCALE, RoundingMode.HALF_UP);
    }

    // entered after the profile was saved = not yet in the profile's cash
    private static boolean enteredAfter(Spending spending, Instant profileUpdatedAt) {
        return profileUpdatedAt == null || spending.createdAt() == null || spending.createdAt().isAfter(profileUpdatedAt);
    }

    private static BigDecimal sum(List<BigDecimal> values) {
        return values.stream().reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    private static BigDecimal nz(BigDecimal value) {
        return value == null ? BigDecimal.ZERO : value;
    }

    static BigDecimal money(BigDecimal value) {
        return value.setScale(2, RoundingMode.HALF_UP);
    }
}
