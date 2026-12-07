package com.ainvest.notification.api.dto;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Digits;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.time.LocalDate;

// category: FOOD, SHOPPING, TRANSPORT, ENTERTAINMENT, HEALTH, EDUCATION, TRAVEL, OTHER (default OTHER);
// spentOn: default today, not in the future, at most 366 days ago
public record SpendingRequest(
        @NotNull @DecimalMin(value = "0.01") @DecimalMax("999999999999999") @Digits(integer = 15, fraction = 2) BigDecimal amount,
        String category,
        @Size(max = 120) String note,
        LocalDate spentOn) {
}
