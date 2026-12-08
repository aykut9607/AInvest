package com.ainvest.marketdata.exception;

// the snapshot store (Couchbase) could not be reached or answered with an error
public class SnapshotStoreUnavailableException extends RuntimeException {
    public SnapshotStoreUnavailableException(String message, Throwable cause) {
        super(message, cause);
    }
}
