package com.ainvest.marketdata.api.controller;

import com.ainvest.marketdata.api.dto.FxHistoryResponse;
import com.ainvest.marketdata.api.dto.FxRateResponse;
import com.ainvest.marketdata.api.dto.FxSnapshotResponse;
import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxSnapshot;
import com.ainvest.marketdata.domain.service.MarketDataService;
import com.ainvest.marketdata.domain.service.SnapshotService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/market")
public class MarketController {

    private final MarketDataService marketDataService;
    private final SnapshotService snapshotService;

    public MarketController(MarketDataService marketDataService, SnapshotService snapshotService) {
        this.marketDataService = marketDataService;
        this.snapshotService = snapshotService;
    }

    // live, from the provider. GET /api/market/fx?base=USD&symbol=TRY
    //   -> {"base":"USD","symbol":"TRY","rate":50.153,"date":"2026-11-06",...}
    @GetMapping("/fx")
    public FxRateResponse getFxRate(@RequestParam(defaultValue = "USD") String base,
                                    @RequestParam(defaultValue = "TRY") String symbol) {
        return FxRateResponse.from(marketDataService.getFxRate(base, symbol));
    }

    // stored, no outside call: works while the provider is down. GET /api/market/fx/latest?base=USD&symbol=TRY
    @GetMapping("/fx/latest")
    public FxSnapshotResponse getLatestSnapshot(@RequestParam(defaultValue = "USD") String base,
                                                @RequestParam(defaultValue = "TRY") String symbol) {
        return FxSnapshotResponse.from(snapshotService.latest(base, symbol));
    }

    // stored rates of the last days (1-90), newest first. GET /api/market/fx/history?base=USD&symbol=TRY&days=30
    @GetMapping("/fx/history")
    public FxHistoryResponse getHistory(@RequestParam(defaultValue = "USD") String base,
                                        @RequestParam(defaultValue = "TRY") String symbol,
                                        @RequestParam(defaultValue = "30") int days) {
        CurrencyPair pair = CurrencyPair.of(base, symbol);
        List<FxSnapshot> snapshots = snapshotService.history(pair.base(), pair.symbol(), days);
        return new FxHistoryResponse(pair.base(), pair.symbol(), days,
                snapshots.stream().map(FxSnapshotResponse::from).toList());
    }
}
