package com.ainvest.identity.config;

import com.ainvest.identity.infrastructure.mail.CodeMailer;
import com.ainvest.identity.infrastructure.mail.LogCodeMailer;
import com.ainvest.identity.infrastructure.mail.SmtpCodeMailer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.mail.javamail.JavaMailSenderImpl;
import org.springframework.scheduling.annotation.EnableAsync;

import java.util.Properties;

// The code e-mails go out through SMTP when identity.mail.host is set (the server: IDENTITY_MAIL_HOST and friends in
// its .env); otherwise they are only written to the log. Our own properties instead of spring.mail.*: an empty
// spring.mail.host would still switch on Spring's sender and every mail would fail.
@Configuration
@EnableAsync
public class MailConfig {

    private static final Logger log = LoggerFactory.getLogger(MailConfig.class);

    @Bean
    public CodeMailer codeMailer(@Value("${identity.mail.host:}") String host,
                                 @Value("${identity.mail.port:587}") int port,
                                 @Value("${identity.mail.username:}") String username,
                                 @Value("${identity.mail.password:}") String password,
                                 @Value("${identity.mail.from:}") String from) {
        if (host.isBlank()) {
            log.warn("identity.mail.host is not set: code e-mails are written to the log, not sent (development only)");
            return new LogCodeMailer();
        }
        JavaMailSenderImpl sender = new JavaMailSenderImpl();
        sender.setHost(host);
        sender.setPort(port);
        sender.setUsername(username);
        sender.setPassword(password);
        sender.setDefaultEncoding("UTF-8");
        Properties props = sender.getJavaMailProperties();
        props.put("mail.smtp.auth", "true");
        props.put("mail.smtp.starttls.enable", "true");
        props.put("mail.smtp.starttls.required", "true");
        props.put("mail.smtp.connectiontimeout", "5000");
        props.put("mail.smtp.timeout", "10000");
        props.put("mail.smtp.writetimeout", "10000");
        return new SmtpCodeMailer(sender, from.isBlank() ? username : from);
    }
}
