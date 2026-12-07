package com.ainvest.notification.exception;

// the user has no Finance profile yet: nothing to forecast (404)
public class ProfileNotFoundException extends RuntimeException {

    public ProfileNotFoundException() {
        super("Financial profile not found. Save your financial profile first.");
    }
}
