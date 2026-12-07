package com.ainvest.notification.domain.alert;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.Forecast;
import com.ainvest.notification.domain.forecast.ForecastEngine;
import com.ainvest.notification.domain.forecast.Spending;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

import static com.ainvest.notification.domain.TestProfiles.ISTANBUL;
import static com.ainvest.notification.domain.TestProfiles.at;
import static com.ainvest.notification.domain.TestProfiles.named;
import static com.ainvest.notification.domain.TestProfiles.payment;
import static com.ainvest.notification.domain.TestProfiles.profile;
import static com.ainvest.notification.domain.TestProfiles.spending;
import static com.ainvest.notification.domain.TestProfiles.tl;
import static org.assertj.core.api.Assertions.assertThat;

class AlertEngineTest {

    private static final LocalDate TODAY = LocalDate.of(2026, 12, 7);
    private final ForecastEngine forecastEngine = new ForecastEngine(ISTANBUL);
    private final AlertEngine engine = new AlertEngine();
    private static final AlertEngine.Settings DEFAULTS = new AlertEngine.Settings(null, 3);

    // income 40.000 on the 15th, rent "Kira" 15.000 on the 9th, loan 8.000 on the 10th, 9.300 spread over the month
    private static FinanceSnapshot base(String cash, LocalDate savedOn) {
        return profile("40000", 15, cash, at(savedOn, 9),
                List.of(named("RENT", "Kira", "15000", 9), payment("CREDIT", "8000", 10), payment("OTHER", "9300", null)));
    }

    private List<Alert> run(FinanceSnapshot p, List<Spending> spendings, LocalDate today, AlertEngine.Settings settings) {
        Forecast f = forecastEngine.forecast(p, spendings, today, 3);
        return engine.alerts(p, f, spendings, settings);
    }

    private static List<Alert> ofType(List<Alert> alerts, AlertType type) {
        return alerts.stream().filter(a -> a.type() == type).toList();
    }

    @Test
    void upcomingPayments_withEnoughCash_areFriendlyReminders() {
        List<Alert> due = ofType(run(base("50000", TODAY), List.of(), TODAY, DEFAULTS), AlertType.PAYMENT_DUE);

        assertThat(due).extracting(Alert::message).containsExactly(
                "2 gün sonra (9 Aralık) Kira ödemen var: 15.000 TL.",
                "3 gün sonra (10 Aralık) Kredi taksiti ödemen var: 8.000 TL.");
        assertThat(due).allMatch(a -> a.severity() == Severity.INFO);
        assertThat(due.getFirst().dedupeKey()).isEqualTo("PAYMENT_DUE:RENT:Kira:2026-12-09");
        assertThat(due.getFirst().facts()).containsEntry("covered", true).containsEntry("daysLeft", 2L);
    }

    @Test
    void anUpcomingPaymentTheCashCannotCover_isAWarningWithTheGap() {
        List<Alert> alerts = run(base("10000", TODAY), List.of(), TODAY, DEFAULTS);

        Alert rent = ofType(alerts, AlertType.PAYMENT_DUE).getFirst();
        assertThat(rent.severity()).isEqualTo(Severity.WARNING);
        assertThat(rent.message()).isEqualTo("2 gün sonra (9 Aralık) Kira ödemen var: 15.000 TL. "
                + "Bu tempoyla o gün tahmini nakdin 9.400 TL olacak; 5.600 TL eksik kalıyor.");

        Alert risk = ofType(alerts, AlertType.SHORTFALL_RISK).getFirst();
        assertThat(risk.severity()).isEqualTo(Severity.CRITICAL);
        assertThat(risk.title()).isEqualTo("Planınla ödeme riskte: Kira");
        assertThat(risk.message()).isEqualTo("Planladığın ödeme ve harcamalarla 2 gün sonra (9 Aralık) Kira ödemesini "
                + "(15.000 TL) karşılayamayabilirsin; 5.600 TL eksik kalıyor. Şu an tahmini nakdin 10.000 TL, aylık gelirin 40.000 TL.");
        // the most urgent warning comes first
        assertThat(alerts.getFirst().severity()).isEqualTo(Severity.CRITICAL);
    }

    @Test
    void aPaymentDueToday_saysToday() {
        LocalDate ninth = LocalDate.of(2026, 12, 9);
        Alert rent = ofType(run(base("50000", ninth), List.of(), ninth, DEFAULTS), AlertType.PAYMENT_DUE).getFirst();

        assertThat(rent.message()).isEqualTo("Bugün Kira ödemen var: 15.000 TL.");
        assertThat(rent.title()).isEqualTo("Bugün ödeme günü: Kira");
    }

    @Test
    void reminderDaysZero_onlyRemindsOnTheDay() {
        assertThat(ofType(run(base("50000", TODAY), List.of(), TODAY, new AlertEngine.Settings(null, 0)), AlertType.PAYMENT_DUE))
                .isEmpty();
    }

    @Test
    void overspending_warnsMonthsAhead_andSaysWhatTheyCanDo() {
        // the case from ForecastEngineTest: pace 15.000 vs plan 9.000 -> the loan of 10 Jan is short by 451,61
        FinanceSnapshot p = profile("30000", 15, "10000", at(TODAY, 9),
                List.of(payment("RENT", "12000", 5), payment("CREDIT", "6000", 10), payment("OTHER", "9000", null)));
        List<Spending> spent = List.of(spending(1, TODAY.minusDays(10), "15000", at(TODAY, 8)));

        Alert risk = ofType(run(p, spent, TODAY, DEFAULTS), AlertType.SHORTFALL_RISK).getFirst();

        assertThat(risk.severity()).isEqualTo(Severity.WARNING);   // more than a month away
        assertThat(risk.title()).isEqualTo("Bu tempoyla ödeme riskte: Kredi taksiti");
        assertThat(risk.message()).isEqualTo("Son 30 günde 15.000 TL harcadın; planın ayda 9.000 TL. Böyle devam edersen "
                + "yaklaşık 1 ay sonra (10 Ocak 2027) Kredi taksiti ödemesini (6.000 TL) karşılayamayabilirsin; 452 TL eksik kalıyor. "
                + "Şu an tahmini nakdin 10.000 TL, aylık gelirin 30.000 TL. "
                + "Harcamalarını planladığın seviyeye (ayda 9.000 TL) indirirsen bu açık oluşmuyor.");
        assertThat(risk.dedupeKey()).isEqualTo("SHORTFALL_RISK:2027-01:Kredi taksiti:PACE");
        assertThat(risk.facts()).containsEntry("overspending", true).containsEntry("planAlsoShort", false)
                .containsEntry("missing", new BigDecimal("451.61"));
    }

    @Test
    void spendingOverTheLimit_isABudgetWarning() {
        List<Spending> spent = List.of(
                spending(1, LocalDate.of(2026, 12, 2), "6000", at(TODAY, 8)),
                spending(2, LocalDate.of(2026, 12, 4), "4000", at(TODAY, 8)));

        Alert budget = ofType(run(base("50000", TODAY), spent, TODAY, DEFAULTS), AlertType.BUDGET_EXCEEDED).getFirst();

        assertThat(budget.message()).isEqualTo("Bu ay 10.000 TL harcadın; aylık harcama limitin 9.300 TL. "
                + "Limitin 700 TL üstündesin ve ayın bitmesine 24 gün var.");
        assertThat(budget.facts()).containsEntry("limitSource", "PROFILE");
        assertThat(budget.dedupeKey()).isEqualTo("BUDGET_EXCEEDED:2026-12");
    }

    @Test
    void spendingNearTheLimit_isANote() {
        List<Spending> spent = List.of(spending(1, LocalDate.of(2026, 12, 2), "8000", at(TODAY, 8)));

        List<Alert> alerts = run(base("50000", TODAY), spent, TODAY, DEFAULTS);

        assertThat(ofType(alerts, AlertType.BUDGET_EXCEEDED)).isEmpty();
        assertThat(ofType(alerts, AlertType.BUDGET_NEAR).getFirst().message()).isEqualTo(
                "Bu ay 8.000 TL harcadın; aylık harcama limitin 9.300 TL. Limite 1.300 TL kaldı ve ayın bitmesine 24 gün var.");
    }

    @Test
    void theUsersOwnLimit_replacesThePlan() {
        List<Spending> spent = List.of(spending(1, LocalDate.of(2026, 12, 2), "10000", at(TODAY, 8)));

        List<Alert> alerts = run(base("50000", TODAY), spent, TODAY, new AlertEngine.Settings(tl("20000"), 3));

        assertThat(ofType(alerts, AlertType.BUDGET_EXCEEDED)).isEmpty();
        assertThat(ofType(alerts, AlertType.BUDGET_NEAR)).isEmpty();
    }

    @Test
    void aBigSpending_isComparedWithTheLimit() {
        List<Spending> spent = List.of(
                spending(11, TODAY, "3000", at(TODAY, 12)),
                spending(12, TODAY.minusDays(1), "5000", at(TODAY, 12)),
                spending(13, TODAY.minusDays(2), "10000", at(TODAY, 12)),
                spending(14, TODAY.minusDays(3), "20000", at(TODAY, 12)),   // too old to point out
                spending(15, TODAY, "2000", at(TODAY, 12)));                // below a quarter of 9.300

        List<Alert> large = ofType(run(base("90000", TODAY), spent, TODAY, DEFAULTS), AlertType.LARGE_SPENDING);

        assertThat(large).extracting(Alert::dedupeKey)
                .containsExactlyInAnyOrder("LARGE_SPENDING:11", "LARGE_SPENDING:12", "LARGE_SPENDING:13");
        assertThat(large).extracting(Alert::message).anySatisfy(m -> assertThat(m).startsWith(
                "Bugün 3.000 TL tutarında bir harcama kaydettin. Bu tek harcama aylık harcama limitinin (9.300 TL) dörtte birinden fazla."));
        assertThat(large).extracting(Alert::message).anySatisfy(m -> assertThat(m).startsWith(
                "6 Aralık günü 5.000 TL tutarında bir harcama kaydettin. Bu tek harcama aylık harcama limitinin (9.300 TL) yarısından fazla."));
        assertThat(large).extracting(Alert::message).anySatisfy(m -> assertThat(m).contains(
                "aylık harcama limitinden (9.300 TL) bile fazla"));
    }

    @Test
    void withoutALimit_aBigSpendingIsComparedWithTheIncome() {
        FinanceSnapshot p = profile("40000", 15, "90000", at(TODAY, 9), List.of(payment("RENT", "15000", 9)));
        List<Spending> spent = List.of(spending(1, TODAY, "4000", at(TODAY, 12)));

        Alert large = ofType(run(p, spent, TODAY, DEFAULTS), AlertType.LARGE_SPENDING).getFirst();

        assertThat(large.message()).contains("aylık gelirinin (40.000 TL) onda birinden fazla");
        assertThat(large.facts()).containsEntry("comparedWith", "MONTHLY_INCOME");
    }

    @Test
    void paymentsAboveTheIncome_areAMonthlyDeficit() {
        FinanceSnapshot p = profile("20000", 1, "500000", at(TODAY, 9),
                List.of(payment("RENT", "15000", 1), payment("OTHER", "10000", null)));

        Alert deficit = ofType(run(p, List.of(), TODAY, DEFAULTS), AlertType.MONTHLY_DEFICIT).getFirst();

        assertThat(deficit.message()).isEqualTo("Aylık ödeme ve harcama planın 25.000 TL, aylık gelirin 20.000 TL. "
                + "Her ay yaklaşık 5.000 TL açık veriyorsun; bu açık nakdinden karşılanıyor.");
    }

    @Test
    void aProfileWithoutDays_isAskedToAddThem() {
        FinanceSnapshot p = new FinanceSnapshot(tl("40000"), null, tl("50000"), at(TODAY, 9), tl("20000"), tl("0"), List.of());

        Alert setup = ofType(run(p, List.of(), TODAY, DEFAULTS), AlertType.SETUP).getFirst();

        assertThat(setup.message()).startsWith("Profiline ödemelerinin günlerini ve maaş gününü eklersen");
        assertThat(setup.dedupeKey()).isEqualTo("SETUP:DUE_DAYS+INCOME_DAY");
    }

    @Test
    void aCompleteProfileWithEnoughMoney_getsOnlyTheReminders() {
        List<Alert> alerts = run(base("80000", TODAY), List.of(), TODAY, DEFAULTS);

        assertThat(alerts).extracting(Alert::type).containsOnly(AlertType.PAYMENT_DUE);
    }

    @Test
    void turkishText_formatsMoneyDatesAndDistances() {
        assertThat(TurkishText.money(new BigDecimal("15234.56"))).isEqualTo("15.235 TL");
        assertThat(TurkishText.money(new BigDecimal("-1200"))).isEqualTo("-1.200 TL");
        assertThat(TurkishText.date(LocalDate.of(2027, 3, 5), TODAY)).isEqualTo("5 Mart 2027");
        assertThat(TurkishText.when(TODAY.plusDays(1), TODAY)).isEqualTo("yarın");
        assertThat(TurkishText.when(TODAY.plusDays(20), TODAY)).isEqualTo("20 gün sonra");
        assertThat(TurkishText.when(TODAY.plusDays(92), TODAY)).isEqualTo("yaklaşık 3 ay sonra");
    }
}
