package com.ainvest.notification.infrastructure.repository;

import com.ainvest.notification.domain.model.BudgetSettings;
import org.springframework.data.jpa.repository.JpaRepository;

public interface BudgetSettingsRepository extends JpaRepository<BudgetSettings, String> {
}
