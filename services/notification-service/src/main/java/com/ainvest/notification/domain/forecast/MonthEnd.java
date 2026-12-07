package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.LocalDate;

// the forecast balance at the end of a month (or on the last forecast day, for the last month)
public record MonthEnd(LocalDate date, BigDecimal balance) {
}
