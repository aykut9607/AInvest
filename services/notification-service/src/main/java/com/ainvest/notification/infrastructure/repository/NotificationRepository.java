package com.ainvest.notification.infrastructure.repository;

import com.ainvest.notification.domain.model.Notification;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

public interface NotificationRepository extends JpaRepository<Notification, Long> {

    // one statement, safe when the daily job and a new spending evaluate the same user at once: the unique
    // (user_id, dedupe_key) constraint decides, a warning that is already there is skipped. Returns 1 = new, 0 = known
    @Modifying
    @Transactional
    @Query(value = """
            INSERT INTO notifications (user_id, type, severity, title, message, event_date, dedupe_key, facts, created_at)
            VALUES (:userId, :type, :severity, :title, :message, :eventDate, :dedupeKey, CAST(:facts AS jsonb), :createdAt)
            ON CONFLICT (user_id, dedupe_key) DO NOTHING
            """, nativeQuery = true)
    int insertIfNew(@Param("userId") String userId, @Param("type") String type, @Param("severity") String severity,
                    @Param("title") String title, @Param("message") String message, @Param("eventDate") LocalDate eventDate,
                    @Param("dedupeKey") String dedupeKey, @Param("facts") String factsJson, @Param("createdAt") Instant createdAt);

    List<Notification> findByUserIdOrderByCreatedAtDescIdDesc(String userId, Pageable page);

    List<Notification> findByUserIdAndReadAtIsNullOrderByCreatedAtDescIdDesc(String userId, Pageable page);

    long countByUserIdAndReadAtIsNull(String userId);

    Optional<Notification> findByIdAndUserId(Long id, String userId);

    @Modifying
    @Transactional
    @Query("update Notification n set n.readAt = :at where n.userId = :userId and n.id = :id and n.readAt is null")
    int markRead(@Param("userId") String userId, @Param("id") Long id, @Param("at") Instant at);

    @Modifying
    @Transactional
    @Query("update Notification n set n.readAt = :at where n.userId = :userId and n.readAt is null")
    int markAllRead(@Param("userId") String userId, @Param("at") Instant at);
}
