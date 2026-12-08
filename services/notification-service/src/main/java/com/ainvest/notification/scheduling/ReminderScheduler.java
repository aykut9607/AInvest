package com.ainvest.notification.scheduling;

import com.ainvest.notification.domain.reminder.Reminder;
import com.ainvest.notification.domain.reminder.ReminderQueue;
import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Payment reminders on time, nearest first. Every evaluation (AlertService.check) plans the user's next reminder
 * moments into the min-heap; this tick only looks at the top of the heap and evaluates just the users whose moment has
 * come, instead of every user. The new PAYMENT_DUE warnings go to the inbox like any other.
 * <p>
 * The heap lives in memory. On start it is rebuilt by evaluating every known user once, which also delivers what was
 * missed while the service was down (a Spring cron that was missed does not run later). The daily job stays as the
 * safety net for the warnings that have no date (budget, deficit, shortfall).
 */
@Component
@ConditionalOnProperty(name = "notification.reminders.enabled", havingValue = "true", matchIfMissing = true)
public class ReminderScheduler {

    private static final Logger log = LoggerFactory.getLogger(ReminderScheduler.class);
    static final String REBUILD_LABEL = "rebuild";

    private final ReminderQueue queue;
    private final AlertService alertService;
    private final WatchedUserRepository watchedUsers;
    private final Clock clock;
    private final Duration retryDelay;
    private volatile boolean rebuilt;

    public ReminderScheduler(ReminderQueue queue, AlertService alertService, WatchedUserRepository watchedUsers, Clock clock,
                             @Value("${notification.reminders.retry-delay}") Duration retryDelay) {
        this.queue = queue;
        this.alertService = alertService;
        this.watchedUsers = watchedUsers;
        this.clock = clock;
        this.retryDelay = retryDelay;
    }

    // users = users evaluated, newAlerts = warnings that reached the inbox, retried = reminders put back for later
    public record Summary(int reminders, int users, int newAlerts, int skipped, int failed, int retried) {
    }

    @Scheduled(fixedDelayString = "${notification.reminders.tick-ms}",
            initialDelayString = "${notification.reminders.initial-delay-ms}")
    public void tick() {
        if (!rebuilt) {
            rebuild();
            rebuilt = true;
        }
        Summary summary = fireDue();
        if (summary.reminders() > 0) {
            log.info("Payment reminders: {} (pending {})", summary, queue.size());
        }
    }

    // evaluates every known user once; their checks fill the heap
    public Summary rebuild() {
        Instant now = clock.instant();
        LocalDate today = LocalDate.ofInstant(now, clock.getZone());
        Summary summary = evaluate(watchedUsers.findAllUserIds(),
                user -> List.of(new Reminder(now, user, today, REBUILD_LABEL)), now);
        log.info("Reminder heap rebuilt: {} (pending {})", summary, queue.size());
        return summary;
    }

    // pops what is due and evaluates each of those users once, however many of their payments are due
    public Summary fireDue() {
        Instant now = clock.instant();
        Map<String, List<Reminder>> byUser = new LinkedHashMap<>();
        List<Reminder> due = queue.pollDue(now);
        for (Reminder reminder : due) {
            byUser.computeIfAbsent(reminder.userId(), u -> new ArrayList<>()).add(reminder);
        }
        Summary summary = evaluate(byUser.keySet(), byUser::get, now);
        return new Summary(due.size(), summary.users(), summary.newAlerts(), summary.skipped(), summary.failed(),
                summary.retried());
    }

    // reminders in the result = users; fireDue puts the number of moments that led here instead
    private Summary evaluate(Iterable<String> users, Function<String, List<Reminder>> remindersOf, Instant now) {
        int count = 0, added = 0, skipped = 0, failed = 0, retried = 0;
        for (String userId : users) {
            count++;
            try {
                // the check plans the user's next moments (AlertService replaces the user's part of the heap)
                added += alertService.check(userId).newAlerts().size();
            } catch (ProfileNotFoundException ex) {
                skipped++;
                queue.remove(userId);
            } catch (RuntimeException ex) {
                failed++;
                retried += retryLater(remindersOf.apply(userId), now);
                log.warn("Reminder check failed for one user: {}", ex.getMessage());
            }
        }
        return new Summary(count, count, added, skipped, failed, retried);
    }

    // Finance down: try again after the delay, but only while the reminder's day lasts; the next morning the daily
    // job evaluates the user anyway
    private int retryLater(List<Reminder> reminders, Instant now) {
        Instant next = now.plus(retryDelay);
        LocalDate nextDay = LocalDate.ofInstant(next, clock.getZone());
        int retried = 0;
        for (Reminder reminder : reminders) {
            LocalDate firedOn = LocalDate.ofInstant(reminder.fireAt(), clock.getZone());
            if (!nextDay.isAfter(firedOn)) {
                queue.add(reminder.withFireAt(next));
                retried++;
            }
        }
        return retried;
    }
}
