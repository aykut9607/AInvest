package com.ainvest.notification.domain.forecast;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

import static com.ainvest.notification.domain.TestProfiles.ISTANBUL;
import static com.ainvest.notification.domain.TestProfiles.at;
import static com.ainvest.notification.domain.TestProfiles.payment;
import static com.ainvest.notification.domain.TestProfiles.profile;
import static com.ainvest.notification.domain.TestProfiles.spending;
import static com.ainvest.notification.domain.TestProfiles.tl;
import static org.assertj.core.api.Assertions.assertThat;

class ForecastEngineTest {

    private final ForecastEngine engine = new ForecastEngine(ISTANBUL);
    private static final LocalDate TODAY = LocalDate.of(2026, 12, 7);

    @Test
    void cashNow_rollsTheSavedCashForward_salaryInPaymentsOutAndTheBiggerOfRecordedOrPlannedSpending() {
        // saved on 30 Nov with 10.000 cash; since then: salary 20.000 (1 Dec), rent 7.000 (5 Dec),
        // spread-out plan 6.200 a month = 200 a day in December -> 7 days = 1.400; recorded since then 2.000
        FinanceSnapshot p = profile("20000", 1, "10000", at(LocalDate.of(2026, 11, 30), 13),
                List.of(payment("RENT", "7000", 5), payment("OTHER", "6200", null)));
        List<Spending> spendings = List.of(
                spending(1, LocalDate.of(2026, 12, 3), "2000", at(LocalDate.of(2026, 12, 3), 20)),
                // entered before the profile was saved: already inside its cash
                spending(2, LocalDate.of(2026, 11, 29), "5000", at(LocalDate.of(2026, 11, 29), 20)));

        Forecast f = engine.forecast(p, spendings, TODAY, 3);

        assertThat(f.cashAsOf()).isEqualTo(LocalDate.of(2026, 11, 30));
        assertThat(f.spendingSinceProfile()).isEqualByComparingTo("2000");
        assertThat(f.cashNow()).isEqualByComparingTo("21000");   // 10000 + 20000 - 7000 - max(2000, 1400)
    }

    @Test
    void cashNow_whenLittleIsRecorded_assumesAtLeastThePlannedSpending() {
        FinanceSnapshot p = profile("20000", 1, "10000", at(LocalDate.of(2026, 11, 30), 13),
                List.of(payment("RENT", "7000", 5), payment("OTHER", "6200", null)));
        List<Spending> spendings = List.of(spending(1, LocalDate.of(2026, 12, 3), "500", at(LocalDate.of(2026, 12, 3), 20)));

        Forecast f = engine.forecast(p, spendings, TODAY, 3);

        assertThat(f.cashNow()).isEqualByComparingTo("21600");   // 10000 + 20000 - 7000 - 1400
    }

    @Test
    void plannedSpending_isTheOutflowWithoutADueDay() {
        FinanceSnapshot p = profile("40000", 15, "20000", at(TODAY, 9),
                List.of(payment("RENT", "15000", 1), payment("BILLS", "2500", 20), payment("CREDIT", "8000", 10),
                        payment("OTHER", "9300", null)));

        Forecast f = engine.forecast(p, List.of(), TODAY, 3);

        assertThat(f.fixedMonthly()).isEqualByComparingTo("25500");
        assertThat(f.plannedVariableMonthly()).isEqualByComparingTo("9300");
        assertThat(f.monthlyOutflow()).isEqualByComparingTo("34800");
        assertThat(f.plan().hasShortfall()).isFalse();
        assertThat(f.overspending()).isFalse();
    }

    @Test
    void aBigSpendingToday_makesTheNextInstallmentShort_withExactNumbers() {
        // cash 20.000, today 12.000 spent -> 8.000. Pace 12.000 a month = 387,10 a day in December.
        // 8, 9, 10 Dec: 3 x 387,10 = 1.161,29 -> 6.838,71 before the 8.000 installment on the 10th
        FinanceSnapshot p = profile("40000", 15, "20000", at(TODAY, 9),
                List.of(payment("RENT", "15000", 1), payment("BILLS", "2500", 20), payment("CREDIT", "8000", 10),
                        payment("OTHER", "9300", null)));
        List<Spending> spendings = List.of(spending(1, TODAY, "12000", at(TODAY, 14)));

        Forecast f = engine.forecast(p, spendings, TODAY, 3);

        assertThat(f.cashNow()).isEqualByComparingTo("8000");
        assertThat(f.pace().monthlyVariableSpending()).isEqualByComparingTo("12000");
        Shortfall s = f.pace().firstShortfall();
        assertThat(s.kind()).isEqualTo(Shortfall.Kind.PAYMENT);
        assertThat(s.date()).isEqualTo(LocalDate.of(2026, 12, 10));
        assertThat(s.label()).isEqualTo("Kredi taksiti");
        assertThat(s.balanceBefore()).isEqualByComparingTo("6838.71");
        assertThat(s.missing()).isEqualByComparingTo("1161.29");
        // even at the plan's 300 a day: 8.000 - 900 = 7.100 < 8.000
        assertThat(f.plan().firstShortfall().balanceBefore()).isEqualByComparingTo("7100");
    }

    @Test
    void spendingAboveThePlan_runsShortInAboutAMonth_whileThePlanItselfIsFine() {
        // income 30.000 on the 15th, rent 12.000 on the 5th, loan 6.000 on the 10th, plan 9.000 spread (net +3.000/month)
        // but the last 30 days were 15.000 (net -3.000/month). Cash 10.000 today (7 Dec): enough for the loan of
        // 10 Dec and for the days until the salary (612,90 left on 14 Dec). PACE: 34 days x 15.000/31 = 16.451,61
        // -> 10.000 + 30.000 - 6.000 - 12.000 - 16.451,61 = 5.548,39 before the installment of 10 Jan
        FinanceSnapshot p = profile("30000", 15, "10000", at(TODAY, 9),
                List.of(payment("RENT", "12000", 5), payment("CREDIT", "6000", 10), payment("OTHER", "9000", null)));
        List<Spending> before = List.of(spending(1, TODAY.minusDays(10), "15000", at(TODAY, 8)));

        Forecast f = engine.forecast(p, before, TODAY, 3);

        assertThat(f.cashNow()).isEqualByComparingTo("10000");   // entered before the profile was saved
        assertThat(f.overspending()).isTrue();
        assertThat(f.plan().hasShortfall()).isFalse();
        Shortfall s = f.pace().firstShortfall();
        assertThat(s.date()).isEqualTo(LocalDate.of(2027, 1, 10));
        assertThat(s.balanceBefore()).isEqualByComparingTo("5548.39");
        assertThat(s.missing()).isEqualByComparingTo("451.61");
    }

    @Test
    void dueDay31_fallsOnTheLastDayOfShorterMonths() {
        LocalDate today = LocalDate.of(2027, 1, 20);
        FinanceSnapshot p = profile("50000", 1, "100000", at(today, 9), List.of(payment("RENT", "1000", 31)));

        Forecast f = engine.forecast(p, List.of(), today, 3);

        assertThat(f.plan().events().stream().filter(e -> e.kind() == CashEvent.Kind.PAYMENT).map(CashEvent::date))
                .containsExactly(LocalDate.of(2027, 1, 31), LocalDate.of(2027, 2, 28), LocalDate.of(2027, 3, 31));
    }

    @Test
    void withoutABreakdown_theWholeOutflowIsSpreadAndTheSalaryToo() {
        FinanceSnapshot p = new FinanceSnapshot(tl("31000"), null, tl("0"), at(TODAY, 9), tl("9000"), tl("3000"), List.of());

        Forecast f = engine.forecast(p, List.of(), TODAY, 1);

        assertThat(f.fixedMonthly()).isEqualByComparingTo("0");
        assertThat(f.plannedVariableMonthly()).isEqualByComparingTo("12000");
        assertThat(f.plan().events()).isEmpty();
        // 31 days of (1.000 - 387,10) from 8 Dec to 7 Jan
        assertThat(f.plan().hasShortfall()).isFalse();
        assertThat(f.plan().monthEnds().getLast().date()).isEqualTo(LocalDate.of(2027, 1, 7));
    }

    @Test
    void noMoneyAndNoFixedPayments_isACashOut() {
        FinanceSnapshot p = profile("10000", 20, "100", at(TODAY, 9), List.of(payment("OTHER", "9300", null)));

        Forecast f = engine.forecast(p, List.of(), TODAY, 1);

        Shortfall s = f.plan().firstShortfall();
        assertThat(s.kind()).isEqualTo(Shortfall.Kind.CASH_OUT);
        assertThat(s.date()).isEqualTo(LocalDate.of(2026, 12, 8));   // 100 - 300 < 0 on the first day
        assertThat(s.missing()).isEqualByComparingTo("200");
    }

    @Test
    void lowestBalanceAndMonthEnds_followTheDays() {
        FinanceSnapshot p = profile("40000", 15, "20000", at(TODAY, 9),
                List.of(payment("CREDIT", "8000", 10), payment("OTHER", "9300", null)));

        Forecast f = engine.forecast(p, List.of(), TODAY, 2);

        // 20.000 - 4 x 300 (8-11 Dec) ... lowest is on 14 Dec, the day before the salary: 20.000 - 8.000 - 7 x 300
        assertThat(f.plan().lowestBalance()).isEqualByComparingTo("9900");
        assertThat(f.plan().lowestBalanceDate()).isEqualTo(LocalDate.of(2026, 12, 14));
        assertThat(f.plan().monthEnds().getFirst().date()).isEqualTo(LocalDate.of(2026, 12, 31));
        assertThat(f.plan().monthEnds().getFirst().balance()).isEqualByComparingTo(new BigDecimal("44800"));
    }
}
