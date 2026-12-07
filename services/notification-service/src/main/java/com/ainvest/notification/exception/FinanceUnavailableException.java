package com.ainvest.notification.exception;

// Finance Profile could not be reached or answered with an error (502: the caller did nothing wrong)
public class FinanceUnavailableException extends RuntimeException {

    public FinanceUnavailableException(String message, Throwable cause) {
        super(message, cause);
    }
}
