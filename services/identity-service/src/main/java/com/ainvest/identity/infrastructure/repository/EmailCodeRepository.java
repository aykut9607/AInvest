package com.ainvest.identity.infrastructure.repository;

import com.ainvest.identity.domain.model.EmailCode;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

public interface EmailCodeRepository extends JpaRepository<EmailCode, UUID> {

    long countByUserIdAndPurposeAndCreatedAtAfter(UUID userId, EmailCode.Purpose purpose, Instant since);

    // the newest code that is still open; older ones were closed when it was made
    Optional<EmailCode> findFirstByUserIdAndPurposeAndUsedAtIsNullOrderByCreatedAtDesc(UUID userId, EmailCode.Purpose purpose);

    // a new code replaces the open ones: only the last mail's code works
    @Modifying
    @Query("update EmailCode c set c.usedAt = :now where c.user.id = :userId and c.purpose = :purpose and c.usedAt is null")
    int closeOpen(@Param("userId") UUID userId, @Param("purpose") EmailCode.Purpose purpose, @Param("now") Instant now);
}
