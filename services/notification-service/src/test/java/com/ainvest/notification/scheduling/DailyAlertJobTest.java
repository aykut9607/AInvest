package com.ainvest.notification.scheduling;

import com.ainvest.notification.domain.service.AlertService;
import com.ainvest.notification.domain.service.Evaluation;
import com.ainvest.notification.exception.FinanceUnavailableException;
import com.ainvest.notification.exception.ProfileNotFoundException;
import com.ainvest.notification.infrastructure.repository.WatchedUserRepository;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class DailyAlertJobTest {

    @Test
    void oneUsersProblem_doesNotStopTheOthers() {
        WatchedUserRepository users = mock(WatchedUserRepository.class);
        AlertService alerts = mock(AlertService.class);
        when(users.findAllUserIds()).thenReturn(List.of("no-profile", "finance-down", "ok"));
        when(alerts.check("no-profile")).thenThrow(new ProfileNotFoundException());
        when(alerts.check("finance-down")).thenThrow(new FinanceUnavailableException("down", null));
        when(alerts.check("ok")).thenReturn(new Evaluation(null, List.of(), List.of(), null, null, null, 3));

        DailyAlertJob.Summary summary = new DailyAlertJob(users, alerts).run();

        assertThat(summary).isEqualTo(new DailyAlertJob.Summary(3, 0, 1, 1));
        verify(alerts).check("ok");
    }
}
