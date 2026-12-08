package com.ainvest.notification.config;

import com.ainvest.notification.domain.alert.AlertEngine;
import com.ainvest.notification.domain.forecast.ForecastEngine;
import com.ainvest.notification.domain.reminder.ReminderPlanner;
import com.ainvest.notification.domain.reminder.ReminderQueue;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.web.client.RestClient;

import java.time.Clock;
import java.time.Duration;
import java.time.LocalTime;
import java.time.ZoneId;

@Configuration
@EnableScheduling
public class NotificationConfig {

    // "today" is a Turkish calendar day; tests replace the clock with a fixed one
    @Bean
    public Clock clock(@Value("${notification.zone}") String zone) {
        return Clock.system(ZoneId.of(zone));
    }

    @Bean
    public ForecastEngine forecastEngine(Clock clock) {
        return new ForecastEngine(clock.getZone());
    }

    @Bean
    public AlertEngine alertEngine() {
        return new AlertEngine();
    }

    // one heap for every user, in memory; rebuilt on start by ReminderScheduler
    @Bean
    public ReminderQueue reminderQueue() {
        return new ReminderQueue();
    }

    @Bean
    public ReminderPlanner reminderPlanner(Clock clock, @Value("${notification.reminders.time}") String time) {
        return new ReminderPlanner(clock.getZone(), LocalTime.parse(time));
    }

    // the timeouts keep a hanging Finance service from blocking a request thread (or the daily job)
    @Bean
    public RestClient financeRestClient(RestClient.Builder builder,
                                        @Value("${notification.finance.base-url}") String baseUrl,
                                        @Value("${notification.finance.connect-timeout}") Duration connectTimeout,
                                        @Value("${notification.finance.read-timeout}") Duration readTimeout) {
        SimpleClientHttpRequestFactory requestFactory = new SimpleClientHttpRequestFactory();
        requestFactory.setConnectTimeout(connectTimeout);
        requestFactory.setReadTimeout(readTimeout);
        return builder.baseUrl(baseUrl).requestFactory(requestFactory).build();
    }
}
