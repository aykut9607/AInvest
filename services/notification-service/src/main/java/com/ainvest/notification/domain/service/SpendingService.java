package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.alert.Alert;
import com.ainvest.notification.domain.model.SpendingCategory;
import com.ainvest.notification.domain.model.SpendingEntry;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.InvalidRequestException;
import com.ainvest.notification.exception.NotFoundException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.repository.SpendingEntryRepository;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.Arrays;
import java.util.List;

@Service
public class SpendingService {

    private static final Logger log = LoggerFactory.getLogger(SpendingService.class);
    // older entries would not change any warning; the range also keeps a listing bounded
    static final int MAX_DAYS_BACK = 366;

    private final SpendingEntryRepository repository;
    private final WatchedUserRepository watchedUsers;
    private final AlertService alertService;
    private final Clock clock;

    public SpendingService(SpendingEntryRepository repository, WatchedUserRepository watchedUsers,
                           AlertService alertService, Clock clock) {
        this.repository = repository;
        this.watchedUsers = watchedUsers;
        this.alertService = alertService;
        this.clock = clock;
    }

    // the result of recording a spending: the saved entry and the warnings it caused right away. alertsAvailable is
    // false when the profile is missing or Finance is down: the entry is still saved, the daily job catches up later
    public record Recorded(SpendingEntry entry, boolean alertsAvailable, List<Alert> newAlerts) {
    }

    public Recorded record(String userId, BigDecimal amount, String category, String note, LocalDate spentOn) {
        LocalDate today = LocalDate.now(clock);
        LocalDate day = spentOn == null ? today : spentOn;
        if (day.isAfter(today)) {
            throw new InvalidRequestException("spentOn cannot be in the future.");
        }
        if (day.isBefore(today.minusDays(MAX_DAYS_BACK))) {
            throw new InvalidRequestException("spentOn can be at most " + MAX_DAYS_BACK + " days ago.");
        }
        SpendingCategory parsed = parseCategory(category);
        String cleanNote = note == null || note.isBlank() ? null : note.trim();

        SpendingEntry saved = repository.save(new SpendingEntry(userId, amount, parsed, cleanNote, day, clock.instant()));
        watchedUsers.watch(userId);

        // the point of recording: an unusual spending is answered at once ("böyle giderse ...")
        try {
            return new Recorded(saved, true, alertService.check(userId).newAlerts());
        } catch (ProfileNotFoundException | FinanceUnavailableException ex) {
            log.info("Spending {} saved without evaluation: {}", saved.getId(), ex.getMessage());
            return new Recorded(saved, false, List.of());
        }
    }

    public List<SpendingEntry> list(String userId, LocalDate from, LocalDate to) {
        LocalDate today = LocalDate.now(clock);
        LocalDate end = to == null ? today : to;
        LocalDate start = from == null ? end.withDayOfMonth(1) : from;
        if (start.isAfter(end)) {
            throw new InvalidRequestException("from must not be after to.");
        }
        if (ChronoUnit.DAYS.between(start, end) > MAX_DAYS_BACK) {
            throw new InvalidRequestException("The range can be at most " + MAX_DAYS_BACK + " days.");
        }
        return repository.findByUserIdAndSpentOnBetweenOrderBySpentOnDescIdDesc(userId, start, end);
    }

    public void delete(String userId, long id) {
        SpendingEntry entry = repository.findByIdAndUserId(id, userId)
                .orElseThrow(() -> new NotFoundException("Spending not found."));
        repository.delete(entry);
    }

    static SpendingCategory parseCategory(String category) {
        if (category == null || category.isBlank()) {
            return SpendingCategory.OTHER;
        }
        try {
            return SpendingCategory.valueOf(category);
        } catch (IllegalArgumentException ex) {
            throw new InvalidRequestException("category must be one of " + Arrays.toString(SpendingCategory.values()) + ".");
        }
    }
}
