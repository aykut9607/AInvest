package com.ainvest.identity.api.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record VerifyEmailRequest(
        @NotBlank(message = "Email is required")
        @Size(max = 255, message = "Email must be at most 255 characters")
        String email,

        @NotBlank(message = "Code is required")
        @Pattern(regexp = "\\s*\\d{6}\\s*", message = "Code must be 6 digits")
        String code) {
}
