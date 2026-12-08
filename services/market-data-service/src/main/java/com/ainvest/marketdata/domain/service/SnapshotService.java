package com.ainvest.marketdata.domain.service;

import com.ainvest.marketdata.config.SnapshotProperties;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxQuote;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.exception.InvalidRequestException;
import com.ainvest.marketdata.exception.SnapshotNotFoundException;
import com.ainvest.marketdata.infrastructure.client.FxRateClient;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;

// fetches the tracked pairs and keeps a snapshot only when the published rate changed, then serves the stored
// rates. Frankfurter publishes once a working day, so an hourly fetch stores about one snapshot a day per pair:
// the history is the rate's history, not a log of identical fetches
@Service
public class SnapshotService {

    public static final int MAX_HISTORY_DAYS = 90;

    private static final Logger log = LoggerFactory.getLogger(SnapshotService.class);

    private final FxRateClient fxRateClient;
    private final SnapshotStore store;
    private final Clock clock;
    private final List<CurrencyPair> pairs;
    private final Duration interval;
    private final Duration retryDelay;
    // when each pair is due next; a pair not in the map is due now (first round after start)
    private final Map<CurrencyPair, Instant> nextFetch = new ConcurrentHashMap<>();

    public SnapshotService(FxRateClient fxRateClient, SnapshotStore store, Clock clock, SnapshotProperties properties) {
        this.fxRateClient = fxRateClient;
        this.store = store;
        this.clock = clock;
        // a mistyped pair stops the service at start, not at the first fetch an hour later
        this.pairs = properties.pairs().stream().map(CurrencyPair::parse).distinct().toList();
        this.interval = properties.interval();
        this.retryDelay = properties.retryDelay();
    }

    public record Summary(int fetched, int saved, int unchanged, int failed) {
    }

    // one round over the pairs that are due. A pair fetched successfully is due again after interval (1 h); a
    // failing one (provider down, store down, network not ready right after start) after retryDelay (5 min), so one
    // bad round does not leave the rates empty for an hour. The others still run. Each fetch goes through the
    // Resilience4j client (retry, circuit breaker)
    public Summary collect() {
        int saved = 0;
        int unchanged = 0;
        int failed = 0;
        int attempted = 0;
        for (CurrencyPair pair : pairs) {
            Instant now = clock.instant();
            if (now.isBefore(nextFetch.getOrDefault(pair, Instant.MIN))) {
                continue;
            }
            attempted++;
            try {
                FxQuote quote = fxRateClient.fetchRate(pair.base(), pair.symbol());
                boolean same = store.latest(pair).map(last -> last.samePublication(quote)).orElse(false);
                if (same) {
                    unchanged++;
                } else {
                    store.save(new FxSnapshot(pair.base(), pair.symbol(), quote.rate(), quote.date(),
                            clock.instant(), FxRateClient.SOURCE));
                    saved++;
                }
                nextFetch.put(pair, now.plus(interval));
            } catch (RuntimeException e) {
                failed++;
                nextFetch.put(pair, now.plus(retryDelay));
                Throwable cause = e.getCause() == null ? e : e.getCause();
                log.warn("FX snapshot for {} failed: {} (cause: {}: {}); next try in {}", pair, e.getMessage(),
                        cause.getClass().getSimpleName(), cause.getMessage(), retryDelay);
            }
        }
        return new Summary(attempted - failed, saved, unchanged, failed);
    }

    public FxSnapshot latest(String base, String symbol) {
        CurrencyPair pair = tracked(base, symbol);
        return store.latest(pair).orElseThrow(() ->
                new SnapshotNotFoundException("No stored rate for " + pair + " yet; the first fetch has not run."));
    }

    // newest first
    public List<FxSnapshot> history(String base, String symbol, int days) {
        if (days < 1 || days > MAX_HISTORY_DAYS) {
            throw new InvalidRequestException("days must be between 1 and " + MAX_HISTORY_DAYS + ".");
        }
        CurrencyPair pair = tracked(base, symbol);
        Instant since = clock.instant().minus(Duration.ofDays(days));
        // a rate changes about once a day; the limit only guards against a misbehaving source
        return store.history(pair, since, days * 24);
    }

    public List<CurrencyPair> pairs() {
        return pairs;
    }

    // only tracked pairs have snapshots: an untracked one is a 404 without a database read
    private CurrencyPair tracked(String base, String symbol) {
        CurrencyPair pair = CurrencyPair.of(base, symbol);
        if (!pairs.contains(pair)) {
            throw new SnapshotNotFoundException(pair + " is not tracked. Tracked pairs: "
                    + pairs.stream().map(CurrencyPair::toString).collect(Collectors.joining(", ")) + ".");
        }
        return pair;
    }
}
