package com.ainvest.marketdata.domain.service;

import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

// where the rate snapshots are kept. Couchbase in the compose stack (MARKET_SNAPSHOT_STORE=couchbase, ADR-0005),
// in memory otherwise (tests, a laptop without Couchbase). A store that cannot be reached throws
// SnapshotStoreUnavailableException
public interface SnapshotStore {

    void save(FxSnapshot snapshot);

    Optional<FxSnapshot> latest(CurrencyPair pair);

    // newest first, fetched at or after since, at most limit
    List<FxSnapshot> history(CurrencyPair pair, Instant since, int limit);
}
