package com.ainvest.marketdata.infrastructure.repository;

import com.ainvest.marketdata.config.SnapshotProperties;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.domain.service.SnapshotStore;
import com.ainvest.marketdata.exception.SnapshotStoreUnavailableException;
import com.couchbase.client.core.error.CouchbaseException;
import com.couchbase.client.core.error.DocumentNotFoundException;
import com.couchbase.client.java.Cluster;
import com.couchbase.client.java.Collection;
import com.couchbase.client.java.json.JsonObject;
import com.couchbase.client.java.query.QueryResult;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import java.util.regex.Pattern;

import static com.couchbase.client.java.kv.UpsertOptions.upsertOptions;
import static com.couchbase.client.java.query.QueryOptions.queryOptions;

// Couchbase (ADR-0005): rate snapshots are small documents that arrive often, are read by key and expire on their
// own - a document store with key-value reads and TTL fits them better than a table.
//   fx::USD::TRY::<fetchedAtMs>  one snapshot, type "fx", expires after ttl (90 days)
//   fx::USD::TRY::latest         a copy of the newest one, type "fx-latest": the latest rate is one key read, no query
// History is a SQL++ query on the index from infra/couchbase/init-market.sh: (base, symbol, fetchedAtMs) WHERE type="fx".
// The Cluster bean comes from Spring Boot (spring.couchbase.connection-string, username, password).
@Component
@ConditionalOnProperty(prefix = "market-data.snapshots", name = "store", havingValue = "couchbase")
public class CouchbaseSnapshotStore implements SnapshotStore {

    static final String TYPE = "fx";
    static final String LATEST_TYPE = "fx-latest";

    // the bucket name is put into the query text (it cannot be a parameter), so it is checked once at start
    private static final Pattern BUCKET_NAME = Pattern.compile("^[A-Za-z0-9_-]{1,100}$");

    private final Cluster cluster;
    private final SnapshotProperties properties;
    private final String historyQuery;

    public CouchbaseSnapshotStore(Cluster cluster, SnapshotProperties properties) {
        if (!BUCKET_NAME.matcher(properties.bucket()).matches()) {
            throw new IllegalStateException("market-data.snapshots.bucket is not a valid bucket name: " + properties.bucket());
        }
        this.cluster = cluster;
        this.properties = properties;
        this.historyQuery = "SELECT s.base, s.symbol, s.rate, s.rateDate, s.fetchedAtMs, s.source FROM `"
                + properties.bucket() + "` AS s"
                // the type as a literal: the index is partial (WHERE type = "fx") and a parameter here could keep the
                // planner from choosing it
                + " WHERE s.type = \"" + TYPE + "\" AND s.base = $base AND s.symbol = $symbol AND s.fetchedAtMs >= $since"
                + " ORDER BY s.fetchedAtMs DESC LIMIT $limit";
    }

    @Override
    public void save(FxSnapshot snapshot) {
        try {
            Collection collection = collection();
            // the snapshot first: if the second write fails, latest is only one step behind, never ahead
            collection.upsert(snapshotId(snapshot), toDocument(snapshot, TYPE), upsertOptions().expiry(properties.ttl()));
            collection.upsert(latestId(snapshot.pair()), toDocument(snapshot, LATEST_TYPE));
        } catch (CouchbaseException e) {
            throw unavailable(e);
        }
    }

    @Override
    public Optional<FxSnapshot> latest(CurrencyPair pair) {
        try {
            return Optional.of(fromDocument(collection().get(latestId(pair)).contentAsObject()));
        } catch (DocumentNotFoundException e) {
            return Optional.empty();
        } catch (CouchbaseException e) {
            throw unavailable(e);
        }
    }

    @Override
    public List<FxSnapshot> history(CurrencyPair pair, Instant since, int limit) {
        try {
            QueryResult result = cluster.query(historyQuery, queryOptions().parameters(JsonObject.create()
                    .put("base", pair.base())
                    .put("symbol", pair.symbol())
                    .put("since", since.toEpochMilli())
                    .put("limit", limit)));
            return result.rowsAsObject().stream().map(CouchbaseSnapshotStore::fromDocument).toList();
        } catch (CouchbaseException e) {
            throw unavailable(e);
        }
    }

    private Collection collection() {
        return cluster.bucket(properties.bucket()).defaultCollection();
    }

    static String snapshotId(FxSnapshot snapshot) {
        return "fx::" + snapshot.base() + "::" + snapshot.symbol() + "::" + snapshot.fetchedAt().toEpochMilli();
    }

    static String latestId(CurrencyPair pair) {
        return "fx::" + pair.base() + "::" + pair.symbol() + "::latest";
    }

    // the rate as text: a JSON number would go through double and could lose digits (50.1530 -> 50.153)
    static JsonObject toDocument(FxSnapshot snapshot, String type) {
        return JsonObject.create()
                .put("type", type)
                .put("base", snapshot.base())
                .put("symbol", snapshot.symbol())
                .put("rate", snapshot.rate().toPlainString())
                .put("rateDate", snapshot.rateDate().toString())
                .put("fetchedAtMs", snapshot.fetchedAt().toEpochMilli())
                .put("source", snapshot.source());
    }

    static FxSnapshot fromDocument(JsonObject document) {
        return new FxSnapshot(
                document.getString("base"),
                document.getString("symbol"),
                new BigDecimal(document.getString("rate")),
                LocalDate.parse(document.getString("rateDate")),
                Instant.ofEpochMilli(document.getLong("fetchedAtMs")),
                document.getString("source"));
    }

    private static SnapshotStoreUnavailableException unavailable(CouchbaseException e) {
        return new SnapshotStoreUnavailableException("The rate store is unavailable", e);
    }
}
