package com.ainvest.marketdata.infrastructure.repository;

import com.ainvest.marketdata.config.SnapshotProperties;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.domain.service.SnapshotStore;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

// the default store: tests and a laptop without Couchbase. Lost on restart. Keeps the same rules as Couchbase:
// a snapshot lives ttl long, and at most maxPerPair snapshots per pair (oldest dropped first)
@Component
@ConditionalOnProperty(prefix = "market-data.snapshots", name = "store", havingValue = "memory", matchIfMissing = true)
public class InMemorySnapshotStore implements SnapshotStore {

    // per pair, oldest first
    private final Map<CurrencyPair, Deque<FxSnapshot>> snapshots = new ConcurrentHashMap<>();
    private final SnapshotProperties properties;
    private final Clock clock;

    public InMemorySnapshotStore(SnapshotProperties properties, Clock clock) {
        this.properties = properties;
        this.clock = clock;
    }

    @Override
    public void save(FxSnapshot snapshot) {
        Deque<FxSnapshot> list = snapshots.computeIfAbsent(snapshot.pair(), pair -> new ArrayDeque<>());
        synchronized (list) {
            list.addLast(snapshot);
            prune(list);
        }
    }

    @Override
    public Optional<FxSnapshot> latest(CurrencyPair pair) {
        Deque<FxSnapshot> list = snapshots.get(pair);
        if (list == null) {
            return Optional.empty();
        }
        synchronized (list) {
            prune(list);
            return Optional.ofNullable(list.peekLast());
        }
    }

    @Override
    public List<FxSnapshot> history(CurrencyPair pair, Instant since, int limit) {
        Deque<FxSnapshot> list = snapshots.get(pair);
        List<FxSnapshot> result = new ArrayList<>();
        if (list == null) {
            return result;
        }
        synchronized (list) {
            prune(list);
            Iterator<FxSnapshot> newestFirst = list.descendingIterator();
            while (newestFirst.hasNext() && result.size() < limit) {
                FxSnapshot snapshot = newestFirst.next();
                if (snapshot.fetchedAt().isBefore(since)) {
                    break;
                }
                result.add(snapshot);
            }
        }
        return result;
    }

    private void prune(Deque<FxSnapshot> list) {
        Instant expired = clock.instant().minus(properties.ttl());
        while (!list.isEmpty() && (list.size() > properties.maxPerPair() || list.peekFirst().fetchedAt().isBefore(expired))) {
            list.removeFirst();
        }
    }
}
