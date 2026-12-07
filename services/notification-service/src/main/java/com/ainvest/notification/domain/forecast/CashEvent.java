package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;
import java.time.LocalDate;

// a salary arriving or a fixed payment leaving on a day of the forecast. The balances include the spread-out
// spending of the days before (and of that day)
public record CashEvent(LocalDate date, Kind kind, String label, String category, BigDecimal amount,
                        BigDecimal balanceBefore, BigDecimal balanceAfter) {

    public enum Kind { INCOME, PAYMENT }
}
