package com.ainvest.identity.api.dto;

// emailVerified: false until the user enters the code from the verification mail (the app can show that step)
public record AuthResponse(String accessToken, String refreshToken, boolean emailVerified) {
}
