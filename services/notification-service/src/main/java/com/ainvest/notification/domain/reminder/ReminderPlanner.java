package com.ainvest.notification.domain.reminder;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.ForecastEngine;
import com.ainvest.notification.domain.forecast.ScheduledPayment;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.YearMonth;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;

/**
 * From the profile's dated payments: the moments the user must be evaluated again so a payment reminder appears on
 * the day it enters the reminder window. AlertEngine warns about a payment from {@code reminderDays} before its due
 * day (PAYMENT_DUE), so that day at {@code fireTime} is the moment.
 * <p>
 * Only moments on a later day than today are planned: the evaluation that calls the planner already sees today's
 * window, and PAYMENT_DUE is stored once per payment and due date, so the due day itself needs no second moment.
 */
public final class ReminderPlanner {

    // this month and the next two: the next occurrence of every payment is always in the plan; each evaluation
    // (at the latest the daily job) plans again
    private static final int MONTHS_AHEAD = 2;

    private final ZoneId zone;
    private final LocalTime fireTime;

    public ReminderPlanner(ZoneId zone, LocalTime fireTime) {
        this.zone = zone;
        this.fireTime = fireTime;
    }

    //example lets say rent is due on the 10th, reminder days 3 and today is the 1st -> one moment on the 7th at fireTime
    // (and the 7th of the next months); on the 8th the next one is the 7th of next month
    public List<Reminder> plan(String userId, FinanceSnapshot profile, int reminderDays, Instant now) {
        LocalDate today = LocalDate.ofInstant(now, zone);
        List<Reminder> plan = new ArrayList<>();
        for (ScheduledPayment payment : profile.datedPayments()) {
            YearMonth month = YearMonth.from(today);
            for (int i = 0; i <= MONTHS_AHEAD; i++, month = month.plusMonths(1)) {
                LocalDate due = month.atDay(ForecastEngine.effectiveDay(payment.dueDay(), month.atDay(1)));
                LocalDate remindOn = due.minusDays(reminderDays);
                if (remindOn.isAfter(today)) {
                    plan.add(new Reminder(remindOn.atTime(fireTime).atZone(zone).toInstant(), userId, due, payment.label()));
                }
            }
        }
        plan.sort(Reminder.ORDER);
        return List.copyOf(plan);
    }
}
