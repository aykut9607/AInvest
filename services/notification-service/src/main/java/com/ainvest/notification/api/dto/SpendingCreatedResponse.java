package com.ainvest.notification.api.dto;

import com.ainvest.notification.domain.alert.Alert;

import java.util.List;

// POST .../spending: the saved entry and the warnings it caused right away (alertsAvailable false = the profile is
// missing or Finance is down; the entry is saved anyway)
public record SpendingCreatedResponse(SpendingResponse spending, boolean alertsAvailable, List<Alert> newAlerts) {
}
