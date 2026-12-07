package com.ainvest.notification.infrastructure.client;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.ScheduledPayment;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;

import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.time.format.DateTimeParseException;
import java.util.List;

// reads a user's profile from Finance Profile, service to service (its port, not the gateway; like Portfolio).
// The service never connects to finance_db.
@Component
public class FinanceProfileClient {

    private final RestClient restClient;

    public FinanceProfileClient(@Qualifier("financeRestClient") RestClient restClient) {
        this.restClient = restClient;
    }

    public FinanceSnapshot getProfile(String userId) {
        FinanceProfileResponse response;
        try {
            response = restClient.get()
                    .uri("/api/Profiles/{userId}", userId)
                    .retrieve()
                    .body(FinanceProfileResponse.class);
        } catch (RestClientResponseException ex) {
            if (ex.getStatusCode().value() == HttpStatus.NOT_FOUND.value()) {
                throw new ProfileNotFoundException();
            }
            throw new FinanceUnavailableException("Finance Profile service answered with an error.", ex);
        } catch (RestClientException ex) {
            throw new FinanceUnavailableException("Finance Profile service is unavailable. Please try again later.", ex);
        }
        if (response == null || !response.success() || response.data() == null) {
            throw new FinanceUnavailableException("Finance Profile service returned an empty profile.", null);
        }
        return toSnapshot(response.data());
    }

    static FinanceSnapshot toSnapshot(FinanceProfileResponse.Data data) {
        List<ScheduledPayment> payments = data.monthlyPayments() == null ? List.of() : data.monthlyPayments().stream()
                .map(p -> new ScheduledPayment(p.category(), p.name(), p.amount(), p.dueDay()))
                .toList();
        return new FinanceSnapshot(data.monthlyIncome(), data.incomeDay(), data.cashReserve(), parseInstant(data.updatedAt()),
                data.monthlyExpenses(), data.monthlyDebtPayment(), payments);
    }

    // .NET writes a UTC DateTime with a "Z" ("2026-12-07T09:15:31.123456Z"); without the zone it is still UTC
    static Instant parseInstant(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return Instant.parse(value);
        } catch (DateTimeParseException ignored) {
            return LocalDateTime.parse(value).toInstant(ZoneOffset.UTC);
        }
    }
}
