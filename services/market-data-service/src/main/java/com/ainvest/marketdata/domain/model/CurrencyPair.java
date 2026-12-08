package com.ainvest.marketdata.domain.model;

import com.ainvest.marketdata.exception.InvalidCurrencyException;

import java.util.Locale;
import java.util.regex.Pattern;

// a checked, upper-case pair such as USD/TRY. Checked before any outside call or database read: a bad input must
// not cost a network round trip, a retry or a query
public record CurrencyPair(String base, String symbol) {

    // ISO 4217 style code: exactly 3 letters, e.g. USD, TRY, EUR
    private static final Pattern CURRENCY_CODE = Pattern.compile("^[A-Z]{3}$");

    public static CurrencyPair of(String base, String symbol) {
        String normalizedBase = normalize(base);
        String normalizedSymbol = normalize(symbol);
        if (!CURRENCY_CODE.matcher(normalizedBase).matches() || !CURRENCY_CODE.matcher(normalizedSymbol).matches()) {
            throw new InvalidCurrencyException("Currency codes must be 3 letters, e.g. base=USD&symbol=TRY.");
        }
        if (normalizedBase.equals(normalizedSymbol)) {
            throw new InvalidCurrencyException("Base and symbol must be different currencies.");
        }
        return new CurrencyPair(normalizedBase, normalizedSymbol);
    }

    // "USD/TRY" (the format of market-data.snapshots.pairs)
    public static CurrencyPair parse(String text) {
        String[] parts = text == null ? new String[0] : text.split("/");
        if (parts.length != 2) {
            throw new InvalidCurrencyException("A pair is written BASE/SYMBOL, e.g. USD/TRY: " + text);
        }
        return of(parts[0], parts[1]);
    }

    @Override
    public String toString() {
        return base + "/" + symbol;
    }

    private static String normalize(String code) {
        return code == null ? "" : code.trim().toUpperCase(Locale.ROOT);
    }
}
