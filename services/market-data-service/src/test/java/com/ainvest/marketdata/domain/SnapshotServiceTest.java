package com.ainvest.marketdata.domain;

import com.ainvest.marketdata.config.SnapshotProperties;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxQuote;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.domain.service.SnapshotService;
import com.ainvest.marketdata.exception.InvalidCurrencyException;
import com.ainvest.marketdata.exception.InvalidRequestException;
import com.ainvest.marketdata.exception.MarketDataUnavailableException;
import com.ainvest.marketdata.exception.SnapshotNotFoundException;
import com.ainvest.marketdata.infrastructure.client.FxRateClient;
import com.ainvest.marketdata.infrastructure.repository.InMemorySnapshotStore;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class SnapshotServiceTest {

    private static final Instant NOW = Instant.parse("2026-12-08T09:00:00Z");
    private static final LocalDate TODAY = LocalDate.of(2026, 12, 8);

    private final FxRateClient client = mock(FxRateClient.class);
    private MutableClock clock;
    private InMemorySnapshotStore store;
    private SnapshotService service;

    @BeforeEach
    void setUp() {
        clock = new MutableClock(NOW);
        SnapshotProperties properties = new SnapshotProperties(true, "memory", List.of("USD/TRY", "eur/try"),
                Duration.ofHours(1), Duration.ofMinutes(5), Duration.ofDays(90), "market", 500);
        store = new InMemorySnapshotStore(properties, clock);
        service = new SnapshotService(client, store, clock, properties);
    }

    @Test
    void firstRound_storesEveryPair() {
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.1520", TODAY));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));

        SnapshotService.Summary summary = service.collect();

        assertThat(summary).isEqualTo(new SnapshotService.Summary(2, 2, 0, 0));
        FxSnapshot usd = service.latest("usd", "try");
        assertThat(usd.rate()).isEqualByComparingTo("43.152");
        assertThat(usd.rateDate()).isEqualTo(TODAY);
        assertThat(usd.fetchedAt()).isEqualTo(NOW);
        assertThat(usd.source()).isEqualTo(FxRateClient.SOURCE);
    }

    @Test
    void sameRateAgain_isNotStoredTwice() {
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.1520", TODAY));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));
        service.collect();

        clock.advance(Duration.ofHours(1));
        // 43.152 and 43.1520 are the same number: no new snapshot
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.152", TODAY));

        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(2, 0, 2, 0));
        assertThat(service.history("USD", "TRY", 1)).hasSize(1);
        assertThat(service.latest("USD", "TRY").fetchedAt()).isEqualTo(NOW);
    }

    @Test
    void newPublication_isStored_historyNewestFirst() {
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.1520", TODAY.minusDays(1)));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY.minusDays(1)));
        service.collect();

        clock.advance(Duration.ofHours(24));
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.2000", TODAY));

        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(2, 1, 1, 0));
        List<FxSnapshot> history = service.history("USD", "TRY", 7);
        assertThat(history).extracting(FxSnapshot::rateDate).containsExactly(TODAY, TODAY.minusDays(1));
    }

    @Test
    void oneFailingPair_doesNotStopTheOthers() {
        when(client.fetchRate("USD", "TRY")).thenThrow(new MarketDataUnavailableException("FX provider is unavailable", null));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));

        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(1, 1, 0, 1));
        assertThat(service.latest("EUR", "TRY").rate()).isEqualByComparingTo("50.01");
        assertThatThrownBy(() -> service.latest("USD", "TRY"))
                .isInstanceOf(SnapshotNotFoundException.class)
                .hasMessageContaining("first fetch");
    }

    @Test
    void failedPair_isTriedAgainAfterTheRetryDelay_successfulOneOnlyAfterTheInterval() {
        when(client.fetchRate("USD", "TRY"))
                .thenThrow(new MarketDataUnavailableException("FX provider is unavailable", null))
                .thenReturn(quote("USD", "TRY", "43.1520", TODAY));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));
        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(1, 1, 0, 1));

        // 4 minutes later nothing is due
        clock.advance(Duration.ofMinutes(4));
        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(0, 0, 0, 0));

        // 5 minutes after the failure only USD/TRY is tried again
        clock.advance(Duration.ofMinutes(1));
        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(1, 1, 0, 0));
        verify(client, times(1)).fetchRate("EUR", "TRY");

        // an hour after its success EUR/TRY is fetched again
        clock.advance(Duration.ofMinutes(55));
        assertThat(service.collect()).isEqualTo(new SnapshotService.Summary(1, 0, 1, 0));
        verify(client, times(2)).fetchRate("EUR", "TRY");
    }

    @Test
    void history_keepsOnlyTheAskedDays() {
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.0000", TODAY.minusDays(10)));
        service.collect();
        clock.advance(Duration.ofDays(10));
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.5000", TODAY));
        service.collect();

        assertThat(service.history("USD", "TRY", 7)).extracting(FxSnapshot::rate)
                .usingComparatorForType(BigDecimal::compareTo, BigDecimal.class)
                .containsExactly(new BigDecimal("43.5"));
        assertThat(service.history("USD", "TRY", 30)).hasSize(2);
    }

    @Test
    void snapshotsOlderThanTheTtl_areGone() {
        when(client.fetchRate("USD", "TRY")).thenReturn(quote("USD", "TRY", "43.0000", TODAY));
        when(client.fetchRate("EUR", "TRY")).thenReturn(quote("EUR", "TRY", "50.0100", TODAY));
        service.collect();

        clock.advance(Duration.ofDays(91));

        assertThatThrownBy(() -> service.latest("USD", "TRY")).isInstanceOf(SnapshotNotFoundException.class);
    }

    @Test
    void untrackedPair_isNotFound_withTheTrackedList() {
        assertThatThrownBy(() -> service.latest("USD", "JPY"))
                .isInstanceOf(SnapshotNotFoundException.class)
                .hasMessage("USD/JPY is not tracked. Tracked pairs: USD/TRY, EUR/TRY.");
    }

    @Test
    void badInput_isRejected() {
        assertThatThrownBy(() -> service.history("USD", "TRY", 0)).isInstanceOf(InvalidRequestException.class);
        assertThatThrownBy(() -> service.history("USD", "TRY", 91)).isInstanceOf(InvalidRequestException.class);
        assertThatThrownBy(() -> service.latest("US", "TRY")).isInstanceOf(InvalidCurrencyException.class);
        assertThatThrownBy(() -> service.latest("TRY", "try")).isInstanceOf(InvalidCurrencyException.class);
    }

    @Test
    void mistypedPairInTheSettings_stopsTheStart() {
        SnapshotProperties bad = new SnapshotProperties(true, "memory", List.of("USDTRY"), Duration.ofHours(1), Duration.ofMinutes(5), Duration.ofDays(90), "market", 500);

        assertThatThrownBy(() -> new SnapshotService(client, store, clock, bad))
                .isInstanceOf(InvalidCurrencyException.class)
                .hasMessageContaining("BASE/SYMBOL");
        assertThat(CurrencyPair.parse(" eur / usd ")).isEqualTo(new CurrencyPair("EUR", "USD"));
    }

    private static FxQuote quote(String base, String symbol, String rate, LocalDate date) {
        return new FxQuote(base, symbol, new BigDecimal(rate), date);
    }

    static final class MutableClock extends Clock {
        private Instant now;

        MutableClock(Instant now) {
            this.now = now;
        }

        void advance(Duration duration) {
            now = now.plus(duration);
        }

        @Override
        public ZoneOffset getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(java.time.ZoneId zone) {
            return this;
        }

        @Override
        public Instant instant() {
            return now;
        }
    }
}
