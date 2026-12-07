package com.ainvest.notification.domain.service;

import com.ainvest.notification.domain.model.Notification;
import com.ainvest.notification.exception.NotFoundException;
import com.ainvest.notification.infrastructure.repository.NotificationRepository;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.util.List;

@Service
public class InboxService {

    private final NotificationRepository repository;
    private final Clock clock;

    public InboxService(NotificationRepository repository, Clock clock) {
        this.repository = repository;
        this.clock = clock;
    }

    public List<Notification> list(String userId, boolean unreadOnly, int limit) {
        PageRequest page = PageRequest.of(0, limit);
        return unreadOnly
                ? repository.findByUserIdAndReadAtIsNullOrderByCreatedAtDescIdDesc(userId, page)
                : repository.findByUserIdOrderByCreatedAtDescIdDesc(userId, page);
    }

    public long unreadCount(String userId) {
        return repository.countByUserIdAndReadAtIsNull(userId);
    }

    // reading twice is fine; an id of another user is "not found"
    public void markRead(String userId, long id) {
        repository.findByIdAndUserId(id, userId).orElseThrow(() -> new NotFoundException("Notification not found."));
        repository.markRead(userId, id, clock.instant());
    }

    public int markAllRead(String userId) {
        return repository.markAllRead(userId, clock.instant());
    }
}
