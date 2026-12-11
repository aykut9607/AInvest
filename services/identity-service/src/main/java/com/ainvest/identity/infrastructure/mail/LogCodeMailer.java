package com.ainvest.identity.infrastructure.mail;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Async;

// No SMTP server configured (local development, CI): the mail is written to the log instead of being sent, so the
// code can be read from there. Never used where IDENTITY_MAIL_HOST is set.
public class LogCodeMailer implements CodeMailer {

    private static final Logger log = LoggerFactory.getLogger(LogCodeMailer.class);

    @Async
    @Override
    public void send(String to, String subject, String body) {
        log.info("[mail not configured, not sent] {}\n{}", subject, body);
    }
}
