package com.ainvest.marketdata.exception;

// no stored snapshot for the pair: it is not tracked, or the first fetch has not happened yet
public class SnapshotNotFoundException extends RuntimeException {
    public SnapshotNotFoundException(String message) {
        super(message);
    }
}
