package com.ainvest.marketdata.api.dto;

import java.util.List;

// newest first; a new snapshot appears only when the published rate changed (about once a working day)
public record FxHistoryResponse(String base, String symbol, int days, List<FxSnapshotResponse> snapshots) {
}
