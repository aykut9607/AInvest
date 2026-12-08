package com.ainvest.marketdata.domain.model;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

// one stored observation of a rate: what the source published (rate, rateDate) and when this service fetched it.
// A new snapshot is stored only when the published rate changed (Frankfurter publishes once a working day)
public record FxSnapshot(String base, String symbol, BigDecimal rate, LocalDate rateDate, Instant fetchedAt, String source) {

    public CurrencyPair pair() {
        return new CurrencyPair(base, symbol);
    }

    // same published value as another snapshot (fetch time aside)
    public boolean samePublication(FxQuote quote) {
        return rateDate.equals(quote.date()) && rate.compareTo(quote.rate()) == 0;
    }
}
