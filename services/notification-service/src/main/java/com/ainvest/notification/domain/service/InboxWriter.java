package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.alert.Alert;
import com.ainvest.notification.infrastructure.repository.NotificationRepository;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.util.ArrayList;
import java.util.List;

// writes warnings to the inbox in one short transaction (the Finance call happens before, outside it)
@Component
public class InboxWriter {

    private final NotificationRepository notifications;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InboxWriter(NotificationRepository notifications, ObjectMapper objectMapper, Clock clock) {
        this.notifications = notifications;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    // returns the warnings that were not in the inbox yet
    @Transactional
    public List<Alert> storeNew(String userId, List<Alert> alerts) {
        List<Alert> added = new ArrayList<>();
        for (Alert alert : alerts) {
            int inserted = notifications.insertIfNew(userId, alert.type().name(), alert.severity().name(), alert.title(),
                    alert.message(), alert.eventDate(), alert.dedupeKey(), toJson(alert), clock.instant());
            if (inserted == 1) {
                added.add(alert);
            }
        }
        return added;
    }

    private String toJson(Alert alert) {
        try {
            return objectMapper.writeValueAsString(alert.facts());
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("Alert facts could not be written as JSON", ex);
        }
    }
}
