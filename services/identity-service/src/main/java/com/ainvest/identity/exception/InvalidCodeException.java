package com.ainvest.identity.exception;

// wrong, expired or already used code; one message for all of them (and for an unknown e-mail)
public class InvalidCodeException extends RuntimeException {
    public InvalidCodeException() {
        super("The code is invalid or has expired");
    }
}
