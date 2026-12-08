package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.alert.Alert;
import com.ainvest.notification.domain.alert.AlertEngine;
import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.Forecast;
import com.ainvest.notification.domain.forecast.ForecastEngine;
import com.ainvest.notification.domain.forecast.Spending;
import com.ainvest.notification.domain.model.BudgetSettings;
import com.ainvest.notification.domain.reminder.ReminderPlanner;
import com.ainvest.notification.domain.reminder.ReminderQueue;
import com.ainvest.notification.domain.model.SpendingEntry;
import com.ainvest.notification.infrastructure.client.FinanceProfileClient;
import com.ainvest.notification.infrastructure.repository.BudgetSettingsRepository;
import com.ainvest.notification.infrastructure.repository.SpendingEntryRepository;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.LocalDate;
import java.time.YearMonth;
import java.util.List;
import java.util.stream.Stream;

// profile (Finance) + recorded spending + settings -> forecast -> warnings -> new ones into the inbox
@Service
public class AlertService {

    private final FinanceProfileClient finance;
    private final SpendingEntryRepository spendingRepository;
    private final BudgetSettingsRepository settingsRepository;
    private final WatchedUserRepository watchedUsers;
    private final InboxWriter inbox;
    private final ForecastEngine forecastEngine;
    private final AlertEngine alertEngine;
    private final ReminderQueue reminders;
    private final ReminderPlanner planner;
    private final Clock clock;
    private final int horizonMonths;

    public AlertService(FinanceProfileClient finance, SpendingEntryRepository spendingRepository,
                        BudgetSettingsRepository settingsRepository, WatchedUserRepository watchedUsers, InboxWriter inbox,
                        ForecastEngine forecastEngine, AlertEngine alertEngine, ReminderQueue reminders,
                        ReminderPlanner planner, Clock clock,
                        @Value("${notification.horizon-months}") int horizonMonths) {
        this.reminders = reminders;
        this.planner = planner;
        this.finance = finance;
        this.spendingRepository = spendingRepository;
        this.settingsRepository = settingsRepository;
        this.watchedUsers = watchedUsers;
        this.inbox = inbox;
        this.forecastEngine = forecastEngine;
        this.alertEngine = alertEngine;
        this.clock = clock;
        this.horizonMonths = horizonMonths;
    }

    // evaluates now and puts the warnings that are new into the inbox (each warning once, see dedupe_key), then plans
    // the user's next payment reminder moments into the heap (ReminderScheduler fires them)
    public Evaluation check(String userId) {
        watchedUsers.watch(userId);
        FinanceSnapshot profile = finance.getProfile(userId);
        Evaluation evaluation = evaluate(userId, profile);
        List<Alert> added = inbox.storeNew(userId, evaluation.alerts());
        reminders.replace(userId, planner.plan(userId, profile, evaluation.reminderDays(), clock.instant()));
        return new Evaluation(evaluation.forecast(), evaluation.alerts(), added, evaluation.monthSpent(),
                evaluation.monthlyLimit(), evaluation.limitSource(), evaluation.reminderDays());
    }

    public Forecast forecast(String userId) {
        watchedUsers.watch(userId);
        return evaluate(userId, finance.getProfile(userId)).forecast();
    }

    Evaluation evaluate(String userId, FinanceSnapshot profile) {
        LocalDate today = LocalDate.now(clock);
        List<Spending> spendings = loadSpendings(userId, profile, today);

        BudgetSettings saved = settingsRepository.findById(userId).orElse(null);
        AlertEngine.Settings settings = new AlertEngine.Settings(
                saved == null ? null : saved.getMonthlyLimit(),
                saved == null ? BudgetSettings.DEFAULT_REMINDER_DAYS : saved.getReminderDays());

        Forecast forecast = forecastEngine.forecast(profile, spendings, today, horizonMonths);
        List<Alert> alerts = alertEngine.alerts(profile, forecast, spendings, settings);

        BigDecimal limit = AlertEngine.effectiveLimit(forecast, settings);
        YearMonth month = YearMonth.from(today);
        BigDecimal monthSpent = spendings.stream()
                .filter(s -> YearMonth.from(s.date()).equals(month))
                .map(Spending::amount).reduce(BigDecimal.ZERO, BigDecimal::add).setScale(2);
        String limitSource = limit == null ? null : settings.monthlyLimit() != null ? "SETTINGS" : "PROFILE";
        return new Evaluation(forecast, alerts, List.of(), monthSpent, limit, limitSource, settings.reminderDays());
    }

    // everything the engines look at: since the profile was saved (cash roll-forward), the last 30 days (pace)
    // and this month (budget)
    private List<Spending> loadSpendings(String userId, FinanceSnapshot profile, LocalDate today) {
        LocalDate profileDay = profile.profileUpdatedAt() == null ? today : LocalDate.ofInstant(profile.profileUpdatedAt(), clock.getZone());
        LocalDate from = Stream.of(profileDay, today.minusDays(31), today.withDayOfMonth(1))
                .min(LocalDate::compareTo).orElse(today);
        return spendingRepository.findByUserIdAndSpentOnBetweenOrderBySpentOnDescIdDesc(userId, from, today).stream()
                .map(AlertService::toSpending)
                .toList();
    }

    static Spending toSpending(SpendingEntry entry) {
        return new Spending(entry.getId(), entry.getSpentOn(), entry.getAmount(), entry.getNote(), entry.getCreatedAt());
    }
}
