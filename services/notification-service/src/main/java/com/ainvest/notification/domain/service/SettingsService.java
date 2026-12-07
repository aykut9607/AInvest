package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.model.BudgetSettings;
import com.ainvest.notification.infrastructure.repository.BudgetSettingsRepository;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.time.Clock;

@Service
public class SettingsService {

    private final BudgetSettingsRepository repository;
    private final WatchedUserRepository watchedUsers;
    private final Clock clock;

    public SettingsService(BudgetSettingsRepository repository, WatchedUserRepository watchedUsers, Clock clock) {
        this.repository = repository;
        this.watchedUsers = watchedUsers;
        this.clock = clock;
    }

    // no row yet = the defaults (no own limit, reminders 3 days ahead)
    public BudgetSettings get(String userId) {
        return repository.findById(userId)
                .orElseGet(() -> new BudgetSettings(userId, null, BudgetSettings.DEFAULT_REMINDER_DAYS, clock.instant()));
    }

    public BudgetSettings save(String userId, BigDecimal monthlyLimit, int reminderDays) {
        watchedUsers.watch(userId);
        return repository.save(new BudgetSettings(userId, monthlyLimit, reminderDays, clock.instant()));
    }
}
