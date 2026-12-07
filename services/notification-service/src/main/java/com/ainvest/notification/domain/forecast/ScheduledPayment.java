package com.ainvest.notification.domain.forecast;

import java.math.BigDecimal;

// one regular monthly payment from the Finance profile. dueDay 1-31 (31 = last day in a shorter month),
// null = no fixed day: then it is part of the month's spread-out spending
public record ScheduledPayment(String category, String name, BigDecimal amount, Integer dueDay) {

    // the name the user gave, otherwise the Turkish name of the category
    public String label() {
        if (name != null && !name.isBlank()) {
            return name.trim();
        }
        return switch (category == null ? "" : category) {
            case "RENT" -> "Kira";
            case "HOME" -> "Ev gideri";
            case "CAR" -> "Araba gideri";
            case "BILLS" -> "Fatura";
            case "CREDIT" -> "Kredi taksiti";
            default -> "Diğer gider";
        };
    }

    public boolean hasDueDay() {
        return dueDay != null;
    }
}
