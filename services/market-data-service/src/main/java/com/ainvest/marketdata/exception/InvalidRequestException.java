package com.ainvest.marketdata.exception;

// a request parameter is out of range (e.g. history days), answered with 400
public class InvalidRequestException extends RuntimeException {
    public InvalidRequestException(String message) {
        super(message);
    }
}
