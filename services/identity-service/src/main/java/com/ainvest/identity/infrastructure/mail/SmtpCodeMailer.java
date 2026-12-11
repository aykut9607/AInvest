package com.ainvest.identity.infrastructure.mail;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.scheduling.annotation.Async;

// Real sending through an SMTP server (Gmail: smtp.gmail.com:587, STARTTLS, an app password). See MailConfig.
public class SmtpCodeMailer implements CodeMailer {

    private static final Logger log = LoggerFactory.getLogger(SmtpCodeMailer.class);

    private final JavaMailSender sender;
    private final String from;

    public SmtpCodeMailer(JavaMailSender sender, String from) {
        this.sender = sender;
        this.from = from;
    }

    @Async
    @Override
    public void send(String to, String subject, String body) {
        SimpleMailMessage message = new SimpleMailMessage();
        message.setFrom(from);
        message.setTo(to);
        message.setSubject(subject);
        message.setText(body);
        try {
            sender.send(message);
        } catch (RuntimeException e) {
            // the address is not logged; the user simply asks for a new code
            log.warn("Code e-mail could not be sent: {}", e.getMessage());
        }
    }
}
