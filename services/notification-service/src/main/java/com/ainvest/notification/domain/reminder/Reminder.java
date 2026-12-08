package com.ainvest.notification.domain.reminder;

import java.time.Instant;
import java.time.LocalDate;
import java.util.Comparator;

// one moment to look at a user again: the day a payment enters the user's reminder window ("3 gün önce hatırlat").
// Firing it only means "evaluate this user now"; the warning itself (text, numbers, dedupe) still comes from AlertEngine
public record Reminder(Instant fireAt, String userId, LocalDate dueDate, String label) {

    // the heap order: earliest moment first; for the same moment the nearest due date first
    public static final Comparator<Reminder> ORDER = Comparator.comparing(Reminder::fireAt)
            .thenComparing(Reminder::dueDate)
            .thenComparing(Reminder::userId)
            .thenComparing(Reminder::label);

    public Reminder withFireAt(Instant newFireAt) {
        return new Reminder(newFireAt, userId, dueDate, label);
    }
}
