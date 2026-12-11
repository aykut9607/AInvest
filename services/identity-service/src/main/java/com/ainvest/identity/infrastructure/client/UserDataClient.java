package com.ainvest.identity.infrastructure.client;

import com.fasterxml.jackson.databind.JsonNode;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

// Read-only view of other services' data for the admin page. Identity never connects to their databases:
// it calls their internal endpoints (not routed by the gateway), the same way Finance calls Financial IQ.
@Component
public class UserDataClient {

    private static final Logger log = LoggerFactory.getLogger(UserDataClient.class);

    private final RestClient finance;
    private final RestClient iq;

    public UserDataClient(@Value("${identity.admin.finance-url}") String financeUrl,
                          @Value("${identity.admin.iq-url}") String iqUrl) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(2_000);
        factory.setReadTimeout(5_000);
        this.finance = RestClient.builder().baseUrl(financeUrl).requestFactory(factory).build();
        this.iq = RestClient.builder().baseUrl(iqUrl).requestFactory(factory).build();
    }

    public record FinanceSummary(BigDecimal monthlyIncome, BigDecimal monthlyExpenses, BigDecimal monthlyDebtPayment,
                                 BigDecimal totalDebt, BigDecimal cashReserve, BigDecimal investmentAmount,
                                 String riskPreference) {
    }

    // The admin page asks "did the score move since the first calculation, and since the last one?":
    // latest, the one before it (null after one calculation) and the first (null after one calculation;
    // with more than HISTORY_LIMIT calculations it is the oldest of the last HISTORY_LIMIT).
    public record IqSummary(int score, String segment, String calculatedAt,
                            Integer previousScore, String previousSegment, String previousCalculatedAt,
                            Integer firstScore, String firstSegment, String firstCalculatedAt,
                            int calculations) {
    }

    // the most Financial IQ's history endpoint returns
    static final int HISTORY_LIMIT = 100;

    // every profile, by user id; empty Optional = Finance could not be reached
    public Optional<Map<String, FinanceSummary>> profiles() {
        try {
            JsonNode body = finance.get().uri("/api/Profiles").retrieve().body(JsonNode.class);
            Map<String, FinanceSummary> byUser = new HashMap<>();
            for (JsonNode p : body.path("data")) {
                byUser.put(p.path("userId").asText(), new FinanceSummary(
                        p.path("monthlyIncome").decimalValue(), p.path("monthlyExpenses").decimalValue(),
                        p.path("monthlyDebtPayment").decimalValue(), p.path("totalDebt").decimalValue(),
                        p.path("cashReserve").decimalValue(), p.path("investmentAmount").decimalValue(),
                        p.path("riskPreference").isNull() ? null : p.path("riskPreference").asText(null)));
            }
            return Optional.of(byUser);
        } catch (RestClientException | NullPointerException e) {
            log.warn("Finance profiles not available for the admin page: {}", e.getMessage());
            return Optional.empty();
        }
    }

    // score history (iq_history, oldest first); Optional.empty() = no score yet;
    // throws IqUnavailable when IQ cannot be reached
    public Optional<IqSummary> latestIq(String userId) {
        try {
            JsonNode points = iq.get().uri("/api/financial-iq/{userId}/history?take={take}", userId, HISTORY_LIMIT)
                    .retrieve().body(JsonNode.class).path("data");
            if (!points.isArray() || points.isEmpty()) {
                return Optional.empty();
            }
            int count = points.size();
            JsonNode now = points.get(count - 1);
            JsonNode before = count > 1 ? points.get(count - 2) : null;
            JsonNode first = count > 1 ? points.get(0) : null;
            return Optional.of(new IqSummary(now.path("score").asInt(), now.path("segment").asText(), now.path("calculatedAt").asText(null),
                    before == null ? null : before.path("score").asInt(),
                    before == null ? null : before.path("segment").asText(),
                    before == null ? null : before.path("calculatedAt").asText(null),
                    first == null ? null : first.path("score").asInt(),
                    first == null ? null : first.path("segment").asText(),
                    first == null ? null : first.path("calculatedAt").asText(null),
                    count));
        } catch (HttpClientErrorException.NotFound e) {
            return Optional.empty();
        } catch (RestClientException | NullPointerException e) {
            throw new IqUnavailable(e);
        }
    }

    public static class IqUnavailable extends RuntimeException {
        IqUnavailable(Throwable cause) {
            super(cause);
        }
    }
}
