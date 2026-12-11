package com.ainvest.identity.exception;

public class NotAdminException extends RuntimeException {
    public NotAdminException() {
        super("This endpoint is for administrators only");
    }
}
