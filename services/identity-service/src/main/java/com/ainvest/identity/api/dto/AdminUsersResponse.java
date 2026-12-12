package com.ainvest.identity.api.dto;

import java.util.List;

// financeAvailable / iqAvailable = false: that service did not answer, so its columns are empty for everyone
public record AdminUsersResponse(int page, int size, long totalUsers, boolean financeAvailable, boolean iqAvailable,
                                 List<AdminUserResponse> users) {
}
