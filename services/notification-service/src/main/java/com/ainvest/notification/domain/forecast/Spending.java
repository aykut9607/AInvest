package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

// one recorded variable spending: the day it was spent and when it was entered (to know whether the cash saved
// in the profile already contains it)
public record Spending(long id, LocalDate date, BigDecimal amount, String note, Instant createdAt) {
}
