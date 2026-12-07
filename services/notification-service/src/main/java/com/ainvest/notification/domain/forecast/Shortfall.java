package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.LocalDate;

// the first point where the forecast cash is not enough.
// PAYMENT: a fixed payment is due and the balance before it is smaller than the payment (missing = the gap).
// CASH_OUT: no fixed payment, but the day's spending pushed the balance below zero (amount = 0).
public record Shortfall(LocalDate date, Kind kind, String label, String category, BigDecimal amount,
                        BigDecimal balanceBefore, BigDecimal missing) {

    public enum Kind { PAYMENT, CASH_OUT }
}
