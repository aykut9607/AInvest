package com.ainvest.marketdata.api;

import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.domain.service.SnapshotStore;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

import static org.hamcrest.Matchers.hasSize;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

// the stored-rate endpoints over HTTP, on the memory store; no provider call is made by these endpoints
@SpringBootTest(properties = {
        "market-data.snapshots.enabled=false",
        "market-data.snapshots.pairs=USD/TRY,GBP/TRY",
        // nothing listens here: any provider call would fail the test
        "market-data.fx.base-url=http://127.0.0.1:9"
})
@AutoConfigureMockMvc
class SnapshotApiTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private SnapshotStore store;

    @Test
    void latestAndHistory_comeFromTheStore() throws Exception {
        Instant now = Instant.now().truncatedTo(ChronoUnit.SECONDS);
        store.save(new FxSnapshot("USD", "TRY", new BigDecimal("43.10"), LocalDate.of(2026, 12, 4),
                now.minus(3, ChronoUnit.DAYS), "test"));
        store.save(new FxSnapshot("USD", "TRY", new BigDecimal("43.15"), LocalDate.of(2026, 12, 7),
                now.minus(1, ChronoUnit.HOURS), "test"));

        mvc.perform(get("/api/market/fx/latest").param("base", "usd").param("symbol", "try"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.base").value("USD"))
                .andExpect(jsonPath("$.rate").value(43.15))
                .andExpect(jsonPath("$.date").value("2026-12-07"))
                .andExpect(jsonPath("$.fetchedAt").value(now.minus(1, ChronoUnit.HOURS).toString()))
                .andExpect(jsonPath("$.source").value("test"));

        mvc.perform(get("/api/market/fx/history").param("days", "2"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.base").value("USD"))
                .andExpect(jsonPath("$.days").value(2))
                .andExpect(jsonPath("$.snapshots", hasSize(1)));

        mvc.perform(get("/api/market/fx/history").param("days", "7"))
                .andExpect(jsonPath("$.snapshots", hasSize(2)))
                .andExpect(jsonPath("$.snapshots[0].date").value("2026-12-07"))
                .andExpect(jsonPath("$.snapshots[1].date").value("2026-12-04"));
    }

    @Test
    void errors() throws Exception {
        mvc.perform(get("/api/market/fx/latest").param("base", "GBP"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.message").value("No stored rate for GBP/TRY yet; the first fetch has not run."));
        mvc.perform(get("/api/market/fx/latest").param("base", "JPY"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.message").value("JPY/TRY is not tracked. Tracked pairs: USD/TRY, GBP/TRY."));
        mvc.perform(get("/api/market/fx/history").param("days", "91"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.message").value("days must be between 1 and 90."));
        mvc.perform(get("/api/market/fx/history").param("base", "U1D"))
                .andExpect(status().isBadRequest());
    }
}
