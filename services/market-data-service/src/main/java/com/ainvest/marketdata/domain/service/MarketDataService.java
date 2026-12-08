package com.ainvest.marketdata.domain.service;

import com.ainvest.marketdata.domain.model.CurrencyPair;
import com.ainvest.marketdata.domain.model.FxQuote;
import com.ainvest.marketdata.infrastructure.client.FxRateClient;
import org.springframework.stereotype.Service;

@Service
public class MarketDataService {

    private final FxRateClient fxRateClient;

    public MarketDataService(FxRateClient fxRateClient) {
        this.fxRateClient = fxRateClient;
    }

    // the live rate, straight from the provider
    public FxQuote getFxRate(String base, String symbol) {
        // checked before the outside call: a bad input must not cost a network round trip or a retry
        CurrencyPair pair = CurrencyPair.of(base, symbol);
        return fxRateClient.fetchRate(pair.base(), pair.symbol());
    }
}
