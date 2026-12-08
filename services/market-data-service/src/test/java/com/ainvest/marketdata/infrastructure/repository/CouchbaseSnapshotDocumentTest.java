package com.ainvest.marketdata.infrastructure.repository;

import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.couchbase.client.java.json.JsonObject;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

import static org.assertj.core.api.Assertions.assertThat;

// the document shape and keys, without a Couchbase server (the server side is checked in the compose stack)
class CouchbaseSnapshotDocumentTest {

    private static final FxSnapshot SNAPSHOT = new FxSnapshot("USD", "TRY", new BigDecimal("43.15200"),
            LocalDate.of(2026, 12, 7), Instant.parse("2026-12-08T09:00:00.123Z"), "frankfurter (ECB reference rates)");

    @Test
    void keys() {
        assertThat(CouchbaseSnapshotStore.snapshotId(SNAPSHOT)).isEqualTo("fx::USD::TRY::1796720400123");
        assertThat(CouchbaseSnapshotStore.latestId(new CurrencyPair("USD", "TRY"))).isEqualTo("fx::USD::TRY::latest");
    }

    @Test
    void document_keepsEveryDigitOfTheRate_andRoundTrips() {
        JsonObject document = CouchbaseSnapshotStore.toDocument(SNAPSHOT, CouchbaseSnapshotStore.TYPE);

        assertThat(document.getString("type")).isEqualTo("fx");
        assertThat(document.getString("rate")).isEqualTo("43.15200");
        assertThat(document.getString("rateDate")).isEqualTo("2026-12-07");
        assertThat(document.getLong("fetchedAtMs")).isEqualTo(1796720400123L);

        // through JSON text, as it comes back from the server
        FxSnapshot back = CouchbaseSnapshotStore.fromDocument(JsonObject.fromJson(document.toString()));
        assertThat(back).isEqualTo(SNAPSHOT);
    }
}
