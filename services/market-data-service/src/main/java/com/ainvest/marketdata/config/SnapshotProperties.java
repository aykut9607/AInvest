package com.ainvest.marketdata.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;
import java.util.List;

// market-data.snapshots.* in application.properties
//   enabled     the fetch job runs (false in tests)
//   store       memory (default) or couchbase (MARKET_SNAPSHOT_STORE=couchbase, needs spring.couchbase.*)
//   pairs       tracked pairs, BASE/SYMBOL
//   interval    a pair fetched successfully is fetched again after this long
//   retryDelay  a pair whose fetch failed is tried again after this long (also how often the job wakes up)
//   ttl         how long a snapshot is kept (Couchbase document expiry; the memory store prunes the same way)
//   bucket      Couchbase bucket
//   maxPerPair  memory store only: at most this many snapshots per pair
@ConfigurationProperties("market-data.snapshots")
public record SnapshotProperties(boolean enabled, String store, List<String> pairs, Duration interval,
                                 Duration retryDelay, Duration ttl, String bucket, int maxPerPair) {
}
