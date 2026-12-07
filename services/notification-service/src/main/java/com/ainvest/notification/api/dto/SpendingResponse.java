package com.ainvest.notification.api.dto;

import com.ainvest.notification.domain.model.SpendingEntry;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

public record SpendingResponse(Long id, BigDecimal amount, String category, String note, LocalDate spentOn, Instant createdAt) {

    public static SpendingResponse from(SpendingEntry e) {
        return new SpendingResponse(e.getId(), e.getAmount(), e.getCategory().name(), e.getNote(), e.getSpentOn(), e.getCreatedAt());
    }
}
