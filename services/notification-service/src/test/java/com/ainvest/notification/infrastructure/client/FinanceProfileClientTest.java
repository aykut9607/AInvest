package com.ainvest.notification.infrastructure.client;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

import java.time.Instant;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

class FinanceProfileClientTest {

    private MockRestServiceServer server;
    private FinanceProfileClient client;

    @BeforeEach
    void setUp() {
        RestClient.Builder builder = RestClient.builder().baseUrl("http://finance.test");
        server = MockRestServiceServer.bindTo(builder).build();
        client = new FinanceProfileClient(builder.build());
    }

    @Test
    void readsTheProfileWithItsPaymentsAndSaveTime() {
        server.expect(requestTo("http://finance.test/api/Profiles/u1")).andRespond(withSuccess("""
                {"data":{"monthlyIncome":40000,"monthlyExpenses":17500,"monthlyDebtPayment":4000,"cashReserve":12000,
                 "incomeDay":15,"riskPreference":null,"updatedAt":"2026-12-07T06:30:00.123456Z",
                 "monthlyPayments":[{"category":"RENT","name":"Kira","amount":15000,"dueDay":1},
                                    {"category":"OTHER","name":null,"amount":2500,"dueDay":null},
                                    {"category":"CREDIT","name":null,"amount":4000,"dueDay":5}]},
                 "success":true,"message":"ok"}""", MediaType.APPLICATION_JSON));

        FinanceSnapshot p = client.getProfile("u1");

        assertThat(p.incomeDay()).isEqualTo(15);
        assertThat(p.cash()).isEqualByComparingTo("12000");
        assertThat(p.profileUpdatedAt()).isEqualTo(Instant.parse("2026-12-07T06:30:00.123456Z"));
        assertThat(p.payments()).hasSize(3);
        assertThat(p.datedPayments()).hasSize(2);
        assertThat(p.payments().getFirst().label()).isEqualTo("Kira");
    }

    @Test
    void anOlderFinanceWithoutTheNewFields_isStillRead() {
        server.expect(requestTo("http://finance.test/api/Profiles/u1")).andRespond(withSuccess("""
                {"data":{"monthlyIncome":40000,"monthlyExpenses":17500,"monthlyDebtPayment":4000,"cashReserve":12000,
                 "updatedAt":"2026-12-07T06:30:00"},"success":true,"message":"ok"}""", MediaType.APPLICATION_JSON));

        FinanceSnapshot p = client.getProfile("u1");

        assertThat(p.payments()).isEmpty();
        assertThat(p.incomeDay()).isNull();
        assertThat(p.profileUpdatedAt()).isEqualTo(Instant.parse("2026-12-07T06:30:00Z"));
    }

    @Test
    void noProfile_isNotFound() {
        server.expect(requestTo("http://finance.test/api/Profiles/u1")).andRespond(withStatus(HttpStatus.NOT_FOUND));

        assertThatThrownBy(() -> client.getProfile("u1")).isInstanceOf(ProfileNotFoundException.class);
    }

    @Test
    void aFinanceError_isUnavailable() {
        server.expect(requestTo("http://finance.test/api/Profiles/u1")).andRespond(withServerError());

        assertThatThrownBy(() -> client.getProfile("u1")).isInstanceOf(FinanceUnavailableException.class);
    }

    @Test
    void anUnsuccessfulEnvelope_isUnavailable() {
        server.expect(requestTo("http://finance.test/api/Profiles/u1"))
                .andRespond(withSuccess("{\"data\":null,\"success\":false,\"message\":\"x\"}", MediaType.APPLICATION_JSON));

        assertThatThrownBy(() -> client.getProfile("u1")).isInstanceOf(FinanceUnavailableException.class);
    }

    @Test
    void theUserIdIsEncodedIntoThePath() {
        server.expect(requestTo("http://finance.test/api/Profiles/a%20b")).andRespond(withStatus(HttpStatus.NOT_FOUND));

        assertThatThrownBy(() -> client.getProfile("a b")).isInstanceOf(ProfileNotFoundException.class);
        server.verify();
    }
}
