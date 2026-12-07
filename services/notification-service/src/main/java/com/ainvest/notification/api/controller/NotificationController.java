package com.ainvest.notification.api.controller;

import com.ainvest.notification.api.dto.AlertsResponse;
import com.ainvest.notification.api.dto.InboxResponse;
import com.ainvest.notification.api.dto.SettingsRequest;
import com.ainvest.notification.api.dto.SettingsResponse;
import com.ainvest.notification.api.dto.SpendingCreatedResponse;
import com.ainvest.notification.api.dto.SpendingRequest;
import com.ainvest.notification.api.dto.SpendingResponse;
import com.ainvest.notification.domain.forecast.Forecast;
import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.domain.service.InboxService;
import com.ainvest.notification.domain.service.SettingsService;
import com.ainvest.notification.domain.service.SpendingService;
import com.ainvest.notification.exception.InvalidRequestException;
import jakarta.validation.Valid;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.util.Map;

// everything is per user: /api/notifications/{userId}/... The gateway lets a token reach only its own userId
// ("sameUser" policy), so the controller does not check tokens itself (like Finance, IQ and Portfolio)
@RestController
@RequestMapping("/api/notifications/{userId}")
public class NotificationController {

    static final int MAX_USER_ID_LENGTH = 100;
    static final int MAX_INBOX_LIMIT = 100;

    private final AlertService alertService;
    private final SpendingService spendingService;
    private final SettingsService settingsService;
    private final InboxService inboxService;

    public NotificationController(AlertService alertService, SpendingService spendingService,
                                  SettingsService settingsService, InboxService inboxService) {
        this.alertService = alertService;
        this.spendingService = spendingService;
        this.settingsService = settingsService;
        this.inboxService = inboxService;
    }

    // the current warnings; the new ones also go into the inbox (each once, so calling again changes nothing)
    @GetMapping("/alerts")
    public AlertsResponse alerts(@PathVariable String userId) {
        return AlertsResponse.from(alertService.check(checkUserId(userId)));
    }

    // the day-by-day cash forecast behind the warnings: PLAN and PACE scenarios, payments and salaries, month ends
    @GetMapping("/forecast")
    public Forecast forecast(@PathVariable String userId) {
        return alertService.forecast(checkUserId(userId));
    }

    @GetMapping("/spending")
    public java.util.List<SpendingResponse> listSpending(
            @PathVariable String userId,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to) {
        return spendingService.list(checkUserId(userId), from, to).stream().map(SpendingResponse::from).toList();
    }

    @PostMapping("/spending")
    public ResponseEntity<SpendingCreatedResponse> recordSpending(@PathVariable String userId,
                                                                  @Valid @RequestBody SpendingRequest request) {
        SpendingService.Recorded recorded = spendingService.record(checkUserId(userId), request.amount(),
                request.category(), request.note(), request.spentOn());
        return ResponseEntity.status(HttpStatus.CREATED).body(new SpendingCreatedResponse(
                SpendingResponse.from(recorded.entry()), recorded.alertsAvailable(), recorded.newAlerts()));
    }

    @DeleteMapping("/spending/{id}")
    public ResponseEntity<Void> deleteSpending(@PathVariable String userId, @PathVariable long id) {
        spendingService.delete(checkUserId(userId), id);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/settings")
    public SettingsResponse settings(@PathVariable String userId) {
        return SettingsResponse.from(settingsService.get(checkUserId(userId)));
    }

    @PutMapping("/settings")
    public SettingsResponse saveSettings(@PathVariable String userId, @Valid @RequestBody SettingsRequest request) {
        return SettingsResponse.from(settingsService.save(checkUserId(userId), request.monthlyLimit(), request.reminderDays()));
    }

    @GetMapping("/inbox")
    public InboxResponse inbox(@PathVariable String userId,
                               @RequestParam(defaultValue = "false") boolean unreadOnly,
                               @RequestParam(defaultValue = "50") int limit) {
        String id = checkUserId(userId);
        if (limit < 1 || limit > MAX_INBOX_LIMIT) {
            throw new InvalidRequestException("limit must be between 1 and " + MAX_INBOX_LIMIT + ".");
        }
        return new InboxResponse(inboxService.unreadCount(id),
                inboxService.list(id, unreadOnly, limit).stream().map(InboxResponse.Item::from).toList());
    }

    @PostMapping("/inbox/{id}/read")
    public ResponseEntity<Void> markRead(@PathVariable String userId, @PathVariable long id) {
        inboxService.markRead(checkUserId(userId), id);
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/inbox/read-all")
    public Map<String, Integer> markAllRead(@PathVariable String userId) {
        return Map.of("updated", inboxService.markAllRead(checkUserId(userId)));
    }

    // same rule as Finance Profile's user_id column
    static String checkUserId(String userId) {
        if (userId == null || userId.isBlank() || userId.length() > MAX_USER_ID_LENGTH) {
            throw new InvalidRequestException("User id is required and must be at most " + MAX_USER_ID_LENGTH + " characters.");
        }
        return userId;
    }
}
