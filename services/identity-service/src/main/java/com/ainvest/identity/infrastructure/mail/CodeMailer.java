package com.ainvest.identity.infrastructure.mail;

// Sends the e-mails that carry a code (password reset, address verification). Implementations send in the
// background (@Async): "forgot password" answers in the same time whether or not the account exists.
public interface CodeMailer {

    void send(String to, String subject, String body);
}
