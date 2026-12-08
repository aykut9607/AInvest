package com.ainvest.notification.domain.reminder;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.ScheduledPayment;
import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;

import static com.ainvest.notification.domain.TestProfiles.ISTANBUL;
import static com.ainvest.notification.domain.TestProfiles.at;
import static com.ainvest.notification.domain.TestProfiles.named;
import static com.ainvest.notification.domain.TestProfiles.payment;
import static com.ainvest.notification.domain.TestProfiles.profile;
import static org.assertj.core.api.Assertions.assertThat;

class ReminderPlannerTest {

    private final ReminderPlanner planner = new ReminderPlanner(ISTANBUL, LocalTime.of(9, 0));

    private static FinanceSnapshot withPayments(LocalDate savedOn, List<ScheduledPayment> payments) {
        return profile("40000", 1, "10000", at(savedOn, 10), payments);
    }

    @Test
    void rentOnThe10th_threeDaysBefore_onThe7thAtTheFireTime_everyMonth() {
        LocalDate today = LocalDate.of(2026, 12, 1);
        FinanceSnapshot profile = withPayments(today, List.of(named("RENT", "Kira", "15000", 10)));

        List<Reminder> plan = planner.plan("u", profile, 3, at(today, 12));

        assertThat(plan).extracting(Reminder::dueDate).containsExactly(
                LocalDate.of(2026, 12, 10), LocalDate.of(2027, 1, 10), LocalDate.of(2027, 2, 10));
        assertThat(plan.get(0).fireAt()).isEqualTo(LocalDate.of(2026, 12, 7).atTime(9, 0).atZone(ISTANBUL).toInstant());
        assertThat(plan).allSatisfy(r -> assertThat(r.label()).isEqualTo("Kira"));
        assertThat(plan).allSatisfy(r -> assertThat(r.userId()).isEqualTo("u"));
    }

    @Test
    void alreadyInsideTheWindow_notPlanned_theEvaluationThatPlansHasSeenIt() {
        LocalDate today = LocalDate.of(2026, 12, 8);
        FinanceSnapshot profile = withPayments(today, List.of(named("RENT", "Kira", "15000", 10)));

        // window of the 10th opens on the 7th (3 days): over; the next is 7 January
        assertThat(planner.plan("u", profile, 3, at(today, 12))).first()
                .extracting(Reminder::dueDate).isEqualTo(LocalDate.of(2027, 1, 10));
        // the window opens today (2 days before the 10th): today's evaluation covers it, even before the fire time
        assertThat(planner.plan("u", profile, 2, at(today, 7))).first()
                .extracting(Reminder::dueDate).isEqualTo(LocalDate.of(2027, 1, 10));
    }

    @Test
    void reminderDaysZero_onTheDueDayItself() {
        LocalDate today = LocalDate.of(2026, 12, 8);
        FinanceSnapshot profile = withPayments(today, List.of(named("BILLS", "Fatura", "900", 9)));

        Reminder first = planner.plan("u", profile, 0, at(today, 12)).get(0);

        assertThat(first.dueDate()).isEqualTo(LocalDate.of(2026, 12, 9));
        assertThat(first.fireAt()).isEqualTo(LocalDate.of(2026, 12, 9).atTime(9, 0).atZone(ISTANBUL).toInstant());
    }

    @Test
    void dayThirtyOne_inFebruary_isTheLastDay_likeTheForecast() {
        LocalDate today = LocalDate.of(2027, 1, 31);
        FinanceSnapshot profile = withPayments(today, List.of(named("CREDIT", "Kredi", "5000", 31)));

        List<Reminder> plan = planner.plan("u", profile, 1, at(today, 12));

        assertThat(plan).extracting(Reminder::dueDate)
                .containsExactly(LocalDate.of(2027, 2, 28), LocalDate.of(2027, 3, 31));
        assertThat(LocalDate.ofInstant(plan.get(0).fireAt(), ISTANBUL)).isEqualTo(LocalDate.of(2027, 2, 27));
    }

    @Test
    void paymentsWithoutADueDay_haveNoReminder_andSeveralPaymentsComeOutNearestFirst() {
        LocalDate today = LocalDate.of(2026, 12, 1);
        FinanceSnapshot profile = withPayments(today, List.of(
                named("CREDIT", "Kredi", "5000", 20), payment("OTHER", "9300", null), named("RENT", "Kira", "15000", 5)));

        List<Reminder> plan = planner.plan("u", profile, 3, at(today, 12));

        assertThat(plan).hasSize(6).isSortedAccordingTo(Reminder.ORDER);
        assertThat(plan).extracting(Reminder::label).startsWith("Kira", "Kredi", "Kira");
    }

    @Test
    void noDatedPayment_emptyPlan() {
        LocalDate today = LocalDate.of(2026, 12, 1);
        assertThat(planner.plan("u", withPayments(today, List.of(payment("OTHER", "9300", null))), 3, at(today, 12)))
                .isEmpty();
    }
}
