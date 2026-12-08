package com.ainvest.notification.domain.reminder;

import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ReminderQueueTest {

    private static final Instant T0 = Instant.parse("2026-12-08T21:00:00Z");
    private static final LocalDate DUE = LocalDate.of(2026, 12, 12);

    private static Reminder at(String user, long minutes, String label) {
        return new Reminder(T0.plusSeconds(minutes * 60), user, DUE, label);
    }

    @Test
    void theNearestComesFirst_whateverTheOrderTheyWereAddedIn() {
        ReminderQueue queue = new ReminderQueue();
        queue.replace("a", List.of(at("a", 30, "Kira")));
        queue.replace("b", List.of(at("b", 10, "Fatura"), at("b", 50, "Kredi")));

        assertThat(queue.peek()).contains(at("b", 10, "Fatura"));
        assertThat(queue.pollDue(T0.plusSeconds(40 * 60)))
                .containsExactly(at("b", 10, "Fatura"), at("a", 30, "Kira"));
        assertThat(queue.size()).isEqualTo(1);
    }

    @Test
    void sameMoment_theNearestDueDateFirst() {
        ReminderQueue queue = new ReminderQueue();
        Reminder later = new Reminder(T0, "a", DUE.plusDays(3), "Kredi");
        Reminder sooner = new Reminder(T0, "b", DUE, "Kira");
        queue.replace("a", List.of(later));
        queue.replace("b", List.of(sooner));

        assertThat(queue.pollDue(T0)).containsExactly(sooner, later);
    }

    @Test
    void nothingBeforeItsMoment() {
        ReminderQueue queue = new ReminderQueue();
        queue.replace("a", List.of(at("a", 10, "Kira")));

        assertThat(queue.pollDue(T0.plusSeconds(599))).isEmpty();
        assertThat(queue.pollDue(T0.plusSeconds(600))).hasSize(1);
        assertThat(queue.size()).isZero();
        assertThat(queue.peek()).isEmpty();
    }

    @Test
    void replace_dropsTheUsersOldPlan_butNotOtherUsers() {
        ReminderQueue queue = new ReminderQueue();
        queue.replace("a", List.of(at("a", 10, "Kira"), at("a", 20, "Fatura")));
        queue.replace("b", List.of(at("b", 15, "Kira")));

        queue.replace("a", List.of(at("a", 40, "Kira")));

        assertThat(queue.size()).isEqualTo(2);
        assertThat(queue.planned("a")).containsExactly(at("a", 40, "Kira"));
        assertThat(queue.pollDue(T0.plusSeconds(3600))).containsExactly(at("b", 15, "Kira"), at("a", 40, "Kira"));
    }

    @Test
    void remove_andAnEmptyPlan_leaveNothingForTheUser() {
        ReminderQueue queue = new ReminderQueue();
        queue.replace("a", List.of(at("a", 10, "Kira")));
        queue.remove("a");

        assertThat(queue.size()).isZero();
        assertThat(queue.peek()).isEmpty();
        assertThat(queue.pollDue(T0.plusSeconds(3600))).isEmpty();
    }

    @Test
    void add_joinsTheCurrentPlan_andIsDroppedByTheNextReplace() {
        ReminderQueue queue = new ReminderQueue();
        queue.replace("a", List.of(at("a", 10, "Kira")));
        queue.add(at("a", 5, "retry"));
        assertThat(queue.planned("a")).containsExactly(at("a", 5, "retry"), at("a", 10, "Kira"));

        queue.replace("a", List.of());
        queue.add(at("b", 5, "retry"));
        assertThat(queue.size()).isEqualTo(1);
        assertThat(queue.planned("b")).hasSize(1);
    }

    @Test
    void aReminderOfAnotherUser_isRefused() {
        ReminderQueue queue = new ReminderQueue();
        assertThatThrownBy(() -> queue.replace("a", List.of(at("b", 1, "Kira"))))
                .isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void replanningManyTimes_doesNotGrowTheHeap() {
        ReminderQueue queue = new ReminderQueue();
        for (int i = 0; i < 10_000; i++) {
            queue.replace("a", List.of(at("a", 10, "Kira"), at("a", 20, "Fatura")));
        }
        assertThat(queue.size()).isEqualTo(2);
        assertThat(queue.heapSize()).isLessThanOrEqualTo(2 * 2 + 64 + 2);
    }

    // the measurement in the README: 100 000 reminders of 20 000 users come out in time order
    @Test
    void manyReminders_comeOutInTimeOrder() {
        Random random = new Random(42);
        ReminderQueue queue = new ReminderQueue();
        int users = 20_000, perUser = 5;
        long start = System.nanoTime();
        for (int u = 0; u < users; u++) {
            List<Reminder> plan = new ArrayList<>();
            for (int i = 0; i < perUser; i++) {
                plan.add(at("u" + u, random.nextInt(60 * 24 * 60), "p" + i));
            }
            queue.replace("u" + u, plan);
        }
        long planned = System.nanoTime();
        List<Reminder> all = queue.pollDue(T0.plusSeconds(61L * 24 * 3600));
        long polled = System.nanoTime();

        assertThat(all).hasSize(users * perUser).isSortedAccordingTo(Reminder.ORDER);
        System.out.printf("ReminderQueue: %d reminders planned in %d ms, all taken in order in %d ms%n",
                all.size(), (planned - start) / 1_000_000, (polled - planned) / 1_000_000);
    }
}
