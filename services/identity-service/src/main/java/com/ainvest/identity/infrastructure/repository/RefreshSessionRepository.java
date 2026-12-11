package com.ainvest.identity.infrastructure.repository;

import com.ainvest.identity.domain.model.RefreshSession;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface RefreshSessionRepository extends JpaRepository<RefreshSession, UUID> {

    Optional<RefreshSession> findByTokenHash(String tokenHash);

    // one DELETE statement: of two refreshes with the same token, only the one that removes the row gets a new token
    @Modifying
    @Query("delete from RefreshSession s where s.tokenHash = :tokenHash")
    int deleteByTokenHash(@Param("tokenHash") String tokenHash);

    @Modifying
    @Query("delete from RefreshSession s where s.user.id = :userId and s.expiresAt < :now")
    int deleteExpired(@Param("userId") UUID userId, @Param("now") Instant now);

    List<RefreshSession> findByUserIdOrderByCreatedAtDesc(UUID userId);

    // after a password reset every device has to sign in again with the new password
    @Modifying
    @Query("delete from RefreshSession s where s.user.id = :userId")
    int deleteAllForUser(@Param("userId") UUID userId);
}
