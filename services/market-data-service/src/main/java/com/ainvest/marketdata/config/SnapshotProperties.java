package com.ainvest.marketdata.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;
import java.util.List;

// market-data.snapshots.* in application.properties
//   enabled     the hourly fetch runs (false in tests)
//   store       memory (default) or couchbase (MARKET_SNAPSHOT_STORE=couchbase, needs spring.couchbase.*)
//   pairs       tracked pairs, BASE/SYMBOL
//   ttl         how long a snapshot is kept (Couchbase document expiry; the memory store prunes the same way)
//   bucket      Couchbase bucket
//   maxPerPair  memory store only: at most this many snapshots per pair
@ConfigurationProperties("market-data.snapshots")
public record SnapshotProperties(boolean enabled, String store, List<String> pairs, Duration ttl, String bucket,
                                 int maxPerPair) {
}
