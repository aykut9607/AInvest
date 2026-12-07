package com.ainvest.notification.infrastructure.client;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.math.BigDecimal;
import java.util.List;

// the part of Finance Profile's GET /api/Profiles/{userId} answer this service reads ({ data, success, message })
@JsonIgnoreProperties(ignoreUnknown = true)
public record FinanceProfileResponse(Data data, boolean success, String message) {

    @JsonIgnoreProperties(ignoreUnknown = true)
    public record Data(BigDecimal monthlyIncome, BigDecimal monthlyExpenses, BigDecimal monthlyDebtPayment,
                       BigDecimal cashReserve, Integer incomeDay, List<Payment> monthlyPayments, String updatedAt) {
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public record Payment(String category, String name, BigDecimal amount, Integer dueDay) {
    }
}
