package com.ainvest.notification.infrastructure.repository;

import com.ainvest.notification.domain.model.SpendingEntry;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

public interface SpendingEntryRepository extends JpaRepository<SpendingEntry, Long> {

    // uses ix_spending_entries_user_spent_on
    List<SpendingEntry> findByUserIdAndSpentOnBetweenOrderBySpentOnDescIdDesc(String userId, LocalDate from, LocalDate to);

    // the owner check is part of the query: another user's id is simply "not found"
    Optional<SpendingEntry> findByIdAndUserId(Long id, String userId);
}
