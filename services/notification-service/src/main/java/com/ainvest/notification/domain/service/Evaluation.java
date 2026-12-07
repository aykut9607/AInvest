package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.alert.Alert;
import com.ainvest.notification.domain.forecast.Forecast;

import java.math.BigDecimal;
import java.util.List;

// one evaluation of a user: the forecast, every current warning, and which of them were new for the inbox.
// monthlyLimit null = no limit (no settings and no planned spread-out spending); limitSource SETTINGS or PROFILE
public record Evaluation(Forecast forecast, List<Alert> alerts, List<Alert> newAlerts, BigDecimal monthSpent,
                         BigDecimal monthlyLimit, String limitSource, int reminderDays) {
}
