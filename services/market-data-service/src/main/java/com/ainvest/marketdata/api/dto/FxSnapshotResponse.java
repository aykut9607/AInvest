package com.ainvest.marketdata.api.dto;

import com.ainvest.marketdata.domain.model.FxSnapshot;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

// a stored rate: date = the day the source published it, fetchedAt = when this service stored it (UTC)
public record FxSnapshotResponse(String base, String symbol, BigDecimal rate, LocalDate date, Instant fetchedAt,
                                 String source) {

    public static FxSnapshotResponse from(FxSnapshot snapshot) {
        return new FxSnapshotResponse(snapshot.base(), snapshot.symbol(), snapshot.rate(), snapshot.rateDate(),
                snapshot.fetchedAt(), snapshot.source());
    }
}
