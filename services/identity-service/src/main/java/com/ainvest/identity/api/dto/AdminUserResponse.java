package com.ainvest.identity.api.dto;

import com.ainvest.identity.infrastructure.client.UserDataClient.FinanceSummary;
import com.ainvest.identity.infrastructure.client.UserDataClient.IqSummary;

import java.time.Instant;

// One account as the admin page shows it: a label (user01, user02 ... in sign-up order), never an e-mail.
// finance / iq are null when the user has no profile / no score yet (or that service is down, see AdminUsersResponse).
public record AdminUserResponse(String label, Long userNo, String role, boolean emailVerified, Instant createdAt,
                                FinanceSummary finance, IqSummary iq) {
}
