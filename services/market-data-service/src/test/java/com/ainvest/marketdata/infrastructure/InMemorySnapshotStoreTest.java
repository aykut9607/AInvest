package com.ainvest.marketdata.infrastructure;

import com.ainvest.marketdata.config.SnapshotProperties;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.infrastructure.repository.InMemorySnapshotStore;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class InMemorySnapshotStoreTest {

    private static final Instant NOW = Instant.parse("2026-12-08T09:00:00Z");
    private static final CurrencyPair USD_TRY = new CurrencyPair("USD", "TRY");

    @Test
    void keepsAtMostMaxPerPair_droppingTheOldest_andPairsAreSeparate() {
        InMemorySnapshotStore store = new InMemorySnapshotStore(
                new SnapshotProperties(true, "memory", List.of("USD/TRY"), Duration.ofHours(1), Duration.ofMinutes(5), Duration.ofDays(90), "market", 3),
                Clock.fixed(NOW, ZoneOffset.UTC));
        for (int i = 4; i >= 0; i--) {
            store.save(snapshot("USD", "TRY", "43." + i, NOW.minus(Duration.ofHours(i))));
        }
        store.save(snapshot("EUR", "TRY", "50.0", NOW));

        List<FxSnapshot> history = store.history(USD_TRY, NOW.minus(Duration.ofDays(1)), 10);

        assertThat(history).extracting(snapshot -> snapshot.rate().toPlainString()).containsExactly("43.0", "43.1", "43.2");
        assertThat(store.latest(USD_TRY)).map(FxSnapshot::rate).contains(new BigDecimal("43.0"));
        assertThat(store.history(USD_TRY, NOW.minus(Duration.ofDays(1)), 2)).hasSize(2);
        assertThat(store.latest(new CurrencyPair("EUR", "TRY"))).isPresent();
        assertThat(store.latest(new CurrencyPair("EUR", "USD"))).isEmpty();
    }

    static FxSnapshot snapshot(String base, String symbol, String rate, Instant fetchedAt) {
        return new FxSnapshot(base, symbol, new BigDecimal(rate), LocalDate.ofInstant(fetchedAt, ZoneOffset.UTC),
                fetchedAt, "test");
    }
}
