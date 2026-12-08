package com.ainvest.notification.integration;

import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.ScheduledPayment;
import com.ainvest.notification.domain.reminder.ReminderQueue;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.client.FinanceProfileClient;
import com.ainvest.notification.scheduling.DailyAlertJob;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * The whole service against the real database (Postgres notification_db: Flyway, JPA, the native upserts), with only
 * Finance Profile replaced. Needs the postgres container, like Identity's contextLoads test. Each run uses its own
 * user id and removes its rows at the end.
 */
// the reminder tick is off: it would evaluate the test user from its own thread while a test counts new warnings
@SpringBootTest(properties = {"notification.scheduler.enabled=true", "notification.reminders.enabled=false"})
@AutoConfigureMockMvc
class NotificationFlowTest {

    private static final ZoneId ISTANBUL = ZoneId.of("Europe/Istanbul");

    @Autowired
    private MockMvc mvc;
    @Autowired
    private JdbcTemplate jdbc;
    @Autowired
    private DailyAlertJob dailyJob;
    @Autowired
    private ReminderQueue reminders;
    @MockitoBean
    private FinanceProfileClient finance;

    private final String userId = "it-" + UUID.randomUUID();

    // the daily job walks every watched user in the real database (e.g. demo accounts from a manual run); for them the
    // fake Finance answers like the real one with no profile, so the job skips them and never writes to their inbox
    @BeforeEach
    void otherUsersHaveNoProfile() {
        when(finance.getProfile(argThat(id -> !userId.equals(id)))).thenThrow(new ProfileNotFoundException());
    }

    @AfterEach
    void removeTheTestUsersRows() {
        for (String table : List.of("notifications", "spending_entries", "budget_settings", "watched_users")) {
            jdbc.update("DELETE FROM " + table + " WHERE user_id = ?", userId);
        }
    }

    // rent due in 2 days, income far away, little cash: a reminder that is not covered and a shortfall
    private FinanceSnapshot tightProfile() {
        LocalDate today = LocalDate.now(ISTANBUL);
        int rentDay = today.plusDays(2).getDayOfMonth();
        int incomeDay = today.plusDays(20).getDayOfMonth();
        return new FinanceSnapshot(new BigDecimal("40000"), incomeDay, new BigDecimal("16000"),
                Instant.now().minus(1, ChronoUnit.HOURS), new BigDecimal("24300"), BigDecimal.ZERO,
                List.of(new ScheduledPayment("RENT", "Kira", new BigDecimal("15000"), rentDay),
                        new ScheduledPayment("OTHER", null, new BigDecimal("9300"), null)));
    }

    @Test
    void aBigSpending_createsWarningsOnce_andTheInboxKeepsThem() throws Exception {
        when(finance.getProfile(userId)).thenReturn(tightProfile());

        // 1. a big spending: saved, evaluated at once, the new warnings come back and land in the inbox
        mvc.perform(post("/api/notifications/{u}/spending", userId).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":5000,\"category\":\"SHOPPING\",\"note\":\"telefon\"}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.alertsAvailable").value(true))
                .andExpect(jsonPath("$.newAlerts[?(@.type == 'LARGE_SPENDING')]").exists())
                .andExpect(jsonPath("$.newAlerts[?(@.type == 'PAYMENT_DUE')].severity").value("WARNING"));
        Integer stored = jdbc.queryForObject("SELECT count(*) FROM notifications WHERE user_id = ?", Integer.class, userId);
        assertThat(stored).isPositive();
        // the same check planned the next rent reminders into the heap (this month's rent is already inside the window)
        LocalDate rentDue = LocalDate.now(ISTANBUL).plusDays(2);
        assertThat(reminders.planned(userId)).isNotEmpty()
                .allSatisfy(r -> assertThat(r.label()).isEqualTo("Kira"))
                .allSatisfy(r -> assertThat(r.dueDate()).isAfter(rentDue))
                .allSatisfy(r -> assertThat(r.fireAt()).isAfter(Instant.now()));

        // 2. asking again: the same warnings, none of them new (dedupe), nothing added to the inbox
        mvc.perform(get("/api/notifications/{u}/alerts", userId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.newCount").value(0))
                .andExpect(jsonPath("$.alerts.length()").value(stored))
                .andExpect(jsonPath("$.cashNow").value(11000.00));
        assertThat(jdbc.queryForObject("SELECT count(*) FROM notifications WHERE user_id = ?", Integer.class, userId))
                .isEqualTo(stored);

        // 3. the daily job sees the user and adds nothing new either
        DailyAlertJob.Summary summary = dailyJob.run();
        assertThat(summary.users()).isPositive();
        assertThat(jdbc.queryForObject("SELECT count(*) FROM notifications WHERE user_id = ?", Integer.class, userId))
                .isEqualTo(stored);

        // 4. inbox: all unread, the facts come back as JSON; read-all empties the unread list
        mvc.perform(get("/api/notifications/{u}/inbox", userId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.unreadCount").value(stored))
                .andExpect(jsonPath("$.items[?(@.type == 'LARGE_SPENDING')].facts.note").value("telefon"));
        mvc.perform(post("/api/notifications/{u}/inbox/read-all", userId))
                .andExpect(jsonPath("$.updated").value(stored));
        mvc.perform(get("/api/notifications/{u}/inbox?unreadOnly=true", userId))
                .andExpect(jsonPath("$.unreadCount").value(0))
                .andExpect(jsonPath("$.items.length()").value(0));
    }

    @Test
    void spendingAndSettings_roundTrip_andAnotherUsersEntryIsNotFound() throws Exception {
        when(finance.getProfile(userId)).thenReturn(tightProfile());

        mvc.perform(put("/api/notifications/{u}/settings", userId).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"monthlyLimit\":20000,\"reminderDays\":1}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.monthlyLimit").value(20000));
        mvc.perform(get("/api/notifications/{u}/settings", userId)).andExpect(jsonPath("$.reminderDays").value(1));

        String body = mvc.perform(post("/api/notifications/{u}/spending", userId).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"amount\":250,\"category\":\"FOOD\"}"))
                .andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        long id = Long.parseLong(body.replaceAll(".*\"id\":(\\d+).*", "$1"));

        mvc.perform(get("/api/notifications/{u}/spending", userId))
                .andExpect(jsonPath("$.length()").value(1))
                .andExpect(jsonPath("$[0].category").value("FOOD"));
        // reminders only 1 day ahead now: the rent in 2 days is not in the list
        mvc.perform(get("/api/notifications/{u}/alerts", userId))
                .andExpect(jsonPath("$.monthlyLimit").value(20000))
                .andExpect(jsonPath("$.limitSource").value("SETTINGS"))
                .andExpect(jsonPath("$.alerts[?(@.type == 'PAYMENT_DUE')]").isEmpty());

        mvc.perform(org.springframework.test.web.servlet.request.MockMvcRequestBuilders
                        .delete("/api/notifications/{u}/spending/{id}", "someone-else", id))
                .andExpect(status().isNotFound());
        mvc.perform(org.springframework.test.web.servlet.request.MockMvcRequestBuilders
                        .delete("/api/notifications/{u}/spending/{id}", userId, id))
                .andExpect(status().isNoContent());
    }

    @Test
    void theForecastShowsBothScenarios() throws Exception {
        when(finance.getProfile(userId)).thenReturn(tightProfile());

        mvc.perform(get("/api/notifications/{u}/forecast", userId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.plan.name").value("PLAN"))
                .andExpect(jsonPath("$.pace.name").value("PACE"))
                // 16.000 covers the rent in 2 days, but the days after it until the salary push the cash below zero
                .andExpect(jsonPath("$.plan.firstShortfall.kind").value("CASH_OUT"))
                .andExpect(jsonPath("$.plan.events[0].kind").value("PAYMENT"))
                .andExpect(jsonPath("$.plan.events[0].label").value("Kira"));
    }
}
