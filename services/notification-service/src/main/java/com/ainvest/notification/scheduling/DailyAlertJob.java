package com.ainvest.notification.scheduling;

import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

// every morning: evaluate every user the service knows and put the new warnings in their inbox ("2 gün sonra kira",
// a payment the forecast can't cover...). Reminders come even when the user records nothing.
// One user's failure (no profile, Finance down) does not stop the others.
@Component
@ConditionalOnProperty(name = "notification.scheduler.enabled", havingValue = "true", matchIfMissing = true)
public class DailyAlertJob {

    private static final Logger log = LoggerFactory.getLogger(DailyAlertJob.class);

    private final WatchedUserRepository watchedUsers;
    private final AlertService alertService;

    public DailyAlertJob(WatchedUserRepository watchedUsers, AlertService alertService) {
        this.watchedUsers = watchedUsers;
        this.alertService = alertService;
    }

    public record Summary(int users, int newAlerts, int skipped, int failed) {
    }

    @Scheduled(cron = "${notification.scheduler.cron}", zone = "${notification.zone}")
    public Summary run() {
        int users = 0, added = 0, skipped = 0, failed = 0;
        for (String userId : watchedUsers.findAllUserIds()) {
            users++;
            try {
                added += alertService.check(userId).newAlerts().size();
            } catch (ProfileNotFoundException ex) {
                skipped++;
            } catch (RuntimeException ex) {
                failed++;
                log.warn("Daily alerts failed for one user: {}", ex.getMessage());
            }
        }
        Summary summary = new Summary(users, added, skipped, failed);
        log.info("Daily alerts: {}", summary);
        return summary;
    }
}
