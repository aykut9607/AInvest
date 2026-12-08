package com.ainvest.notification.scheduling;

import com.ainvest.notification.domain.reminder.Reminder;
import com.ainvest.notification.domain.reminder.ReminderQueue;
import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.domain.service.Evaluation;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.Collections;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class ReminderSchedulerTest {

    private static final ZoneId ISTANBUL = ZoneId.of("Europe/Istanbul");
    // 8 Dec 2026 10:00 in Istanbul
    private static final Instant NOW = LocalDate.of(2026, 12, 8).atTime(10, 0).atZone(ISTANBUL).toInstant();
    private static final LocalDate DUE = LocalDate.of(2026, 12, 11);

    private final ReminderQueue queue = new ReminderQueue();
    private final AlertService alerts = mock(AlertService.class);
    private final WatchedUserRepository watched = mock(WatchedUserRepository.class);
    private final ReminderScheduler scheduler = new ReminderScheduler(queue, alerts, watched,
            Clock.fixed(NOW, ISTANBUL), Duration.ofMinutes(5));

    private static Evaluation withNewAlerts(int count) {
        return new Evaluation(null, List.of(), Collections.nCopies(count, null), null, null, null, 3);
    }

    private static Reminder reminder(String user, Instant at, String label) {
        return new Reminder(at, user, DUE, label);
    }

    @Test
    void onlyUsersWhoseMomentHasCome_once_evenWithSeveralPaymentsDue() {
        queue.replace("a", List.of(reminder("a", NOW.minusSeconds(60), "Kira"), reminder("a", NOW.minusSeconds(30), "Fatura")));
        queue.replace("b", List.of(reminder("b", NOW.plusSeconds(3600), "Kira")));
        when(alerts.check("a")).thenReturn(withNewAlerts(2));

        ReminderScheduler.Summary summary = scheduler.fireDue();

        assertThat(summary).isEqualTo(new ReminderScheduler.Summary(2, 1, 2, 0, 0, 0));
        verify(alerts, times(1)).check("a");
        verify(alerts, never()).check("b");
        assertThat(queue.planned("b")).hasSize(1);
    }

    @Test
    void nothingDue_nobodyEvaluated() {
        queue.replace("a", List.of(reminder("a", NOW.plusSeconds(1), "Kira")));

        assertThat(scheduler.fireDue()).isEqualTo(new ReminderScheduler.Summary(0, 0, 0, 0, 0, 0));
        verify(alerts, never()).check("a");
    }

    @Test
    void profileGone_theUsersRemindersAreDropped() {
        queue.replace("a", List.of(reminder("a", NOW.minusSeconds(60), "Kira"), reminder("a", NOW.plusSeconds(86_400), "Kira")));
        when(alerts.check("a")).thenThrow(new ProfileNotFoundException());

        assertThat(scheduler.fireDue().skipped()).isEqualTo(1);
        assertThat(queue.size()).isZero();
    }

    @Test
    void financeDown_triedAgainAfterTheDelay_whileTheDayLasts() {
        Instant early = LocalDate.of(2026, 12, 8).atStartOfDay(ISTANBUL).toInstant();
        Instant yesterday = early.minusSeconds(3600);
        queue.replace("a", List.of(reminder("a", early, "Kira"), reminder("a", yesterday, "Fatura")));
        when(alerts.check("a")).thenThrow(new FinanceUnavailableException("down", null));

        ReminderScheduler.Summary summary = scheduler.fireDue();

        assertThat(summary.failed()).isEqualTo(1);
        assertThat(summary.retried()).isEqualTo(1);
        assertThat(queue.planned("a")).containsExactly(reminder("a", NOW.plus(Duration.ofMinutes(5)), "Kira"));
    }

    @Test
    void rebuild_evaluatesEveryKnownUser_andRetriesThoseFinanceCouldNotAnswer() {
        when(watched.findAllUserIds()).thenReturn(List.of("ok", "gone", "down"));
        when(alerts.check("ok")).thenReturn(withNewAlerts(1));
        when(alerts.check("gone")).thenThrow(new ProfileNotFoundException());
        when(alerts.check("down")).thenThrow(new FinanceUnavailableException("down", null));

        ReminderScheduler.Summary summary = scheduler.rebuild();

        assertThat(summary).isEqualTo(new ReminderScheduler.Summary(3, 3, 1, 1, 1, 1));
        assertThat(queue.planned("down")).extracting(Reminder::fireAt).containsExactly(NOW.plus(Duration.ofMinutes(5)));
    }

    @Test
    void tick_rebuildsOnce_thenOnlyFiresWhatIsDue() {
        when(watched.findAllUserIds()).thenReturn(List.of("ok"));
        when(alerts.check("ok")).thenReturn(withNewAlerts(0));

        scheduler.tick();
        scheduler.tick();

        verify(watched, times(1)).findAllUserIds();
        verify(alerts, times(1)).check("ok");
    }
}
