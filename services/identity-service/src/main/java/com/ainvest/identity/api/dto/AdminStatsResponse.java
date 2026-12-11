package com.ainvest.identity.api.dto;

public record AdminStatsResponse(long totalUsers, long verifiedUsers, long registeredLast7Days, long admins) {
}
