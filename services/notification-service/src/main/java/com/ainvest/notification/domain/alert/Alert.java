package com.ainvest.notification.domain.alert;

import java.time.LocalDate;
import java.util.Map;

// one warning for the user. title and message are ready-to-show Turkish text built by code from the numbers in
// facts; the AI may phrase it differently but must not change or add numbers. dedupeKey identifies what the warning
// is about, so the inbox gets it once
public record Alert(AlertType type, Severity severity, String title, String message, LocalDate eventDate,
                    String dedupeKey, Map<String, Object> facts) {
}
