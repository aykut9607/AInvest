package com.ainvest.notification.api.dto;

// the one error shape of the Spring services: { "message": "..." }
public record ErrorResponse(String message) {
}
