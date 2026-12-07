package com.ainvest.notification.api.controller;

import com.ainvest.notification.domain.model.SpendingCategory;
import com.ainvest.notification.domain.model.SpendingEntry;
import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.domain.service.InboxService;
import com.ainvest.notification.domain.service.SettingsService;
import com.ainvest.notification.domain.service.SpendingService;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.InvalidRequestException;
import com.ainvest.notification.exception.NotFoundException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

// HTTP rules of the controller (status codes, validation, error shape); the services are mocks
@WebMvcTest(NotificationController.class)
class NotificationControllerTest {

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private AlertService alertService;
    @MockitoBean
    private SpendingService spendingService;
    @MockitoBean
    private SettingsService settingsService;
    @MockitoBean
    private InboxService inboxService;

    @Test
    void recordingASpending_returns201WithTheEntryAndTheNewWarnings() throws Exception {
        SpendingEntry entry = new SpendingEntry("u1", new BigDecimal("1200.50"), SpendingCategory.FOOD, "market",
                LocalDate.of(2026, 12, 7), Instant.parse("2026-12-07T10:00:00Z"));
        when(spendingService.record(eq("u1"), any(), eq("FOOD"), eq("market"), any()))
                .thenReturn(new SpendingService.Recorded(entry, true, List.of()));

        mvc.perform(post("/api/notifications/u1/spending").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":1200.50,\"category\":\"FOOD\",\"note\":\"market\"}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.spending.amount").value(1200.50))
                .andExpect(jsonPath("$.spending.category").value("FOOD"))
                .andExpect(jsonPath("$.spending.spentOn").value("2026-12-07"))
                .andExpect(jsonPath("$.alertsAvailable").value(true));
    }

    @Test
    void aZeroOrMissingAmount_is400() throws Exception {
        mvc.perform(post("/api/notifications/u1/spending").contentType(MediaType.APPLICATION_JSON).content("{\"amount\":0}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.message").value(org.hamcrest.Matchers.startsWith("amount:")));
        mvc.perform(post("/api/notifications/u1/spending").contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isBadRequest());
        mvc.perform(post("/api/notifications/u1/spending").contentType(MediaType.APPLICATION_JSON).content("not json"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.message").value("Request body is missing or malformed."));
        verifyNoInteractions(spendingService);
    }

    @Test
    void aRuleTheServiceRejects_is400() throws Exception {
        when(spendingService.record(any(), any(), any(), any(), any()))
                .thenThrow(new InvalidRequestException("spentOn cannot be in the future."));

        mvc.perform(post("/api/notifications/u1/spending").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":10,\"spentOn\":\"2099-01-01\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.message").value("spentOn cannot be in the future."));
    }

    @Test
    void alerts_withoutAProfile_is404_andFinanceDown_is502() throws Exception {
        when(alertService.check("u1")).thenThrow(new ProfileNotFoundException());
        when(alertService.check("u2")).thenThrow(new FinanceUnavailableException("Finance Profile service is unavailable. Please try again later.", null));

        mvc.perform(get("/api/notifications/u1/alerts"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.message").value("Financial profile not found. Save your financial profile first."));
        mvc.perform(get("/api/notifications/u2/alerts")).andExpect(status().isBadGateway());
    }

    @Test
    void aUserIdLongerThan100_is400() throws Exception {
        mvc.perform(get("/api/notifications/" + "a".repeat(101) + "/alerts")).andExpect(status().isBadRequest());
        verifyNoInteractions(alertService);
    }

    @Test
    void settings_areValidated() throws Exception {
        mvc.perform(put("/api/notifications/u1/settings").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"monthlyLimit\":-1,\"reminderDays\":3}"))
                .andExpect(status().isBadRequest());
        mvc.perform(put("/api/notifications/u1/settings").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"monthlyLimit\":5000,\"reminderDays\":8}"))
                .andExpect(status().isBadRequest());
        mvc.perform(put("/api/notifications/u1/settings").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"monthlyLimit\":5000}"))
                .andExpect(status().isBadRequest());
        verifyNoInteractions(settingsService);
    }

    @Test
    void inbox_limitOutOfRange_is400_andAnUnknownIdIs404() throws Exception {
        mvc.perform(get("/api/notifications/u1/inbox?limit=0")).andExpect(status().isBadRequest());
        mvc.perform(get("/api/notifications/u1/inbox?limit=101")).andExpect(status().isBadRequest());
        doThrow(new NotFoundException("Notification not found.")).when(inboxService).markRead(eq("u1"), anyLong());
        mvc.perform(post("/api/notifications/u1/inbox/99/read")).andExpect(status().isNotFound());
        mvc.perform(post("/api/notifications/u1/inbox/abc/read")).andExpect(status().isBadRequest());
    }
}
