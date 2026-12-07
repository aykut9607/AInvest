package com.ainvest.notification.api.dto;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Digits;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;

// monthlyLimit null = use the profile's planned spread-out spending as the limit
public record SettingsRequest(
        @DecimalMin("0") @DecimalMax("999999999999999") @Digits(integer = 15, fraction = 2) BigDecimal monthlyLimit,
        @NotNull @Min(0) @Max(7) Integer reminderDays) {
}
