package com.ainvest.notification.api.dto;

import com.ainvest.notification.domain.model.Notification;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

public record InboxResponse(long unreadCount, List<Item> items) {

    public record Item(Long id, String type, String severity, String title, String message, LocalDate eventDate,
                       Map<String, Object> facts, Instant createdAt, Instant readAt) {

        public static Item from(Notification n) {
            return new Item(n.getId(), n.getType(), n.getSeverity(), n.getTitle(), n.getMessage(), n.getEventDate(),
                    n.getFacts(), n.getCreatedAt(), n.getReadAt());
        }
    }
}
