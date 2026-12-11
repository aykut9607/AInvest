package com.ainvest.identity.domain.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import java.util.Locale;

// Turns an e-mail address into the value kept in users.email_hash: HMAC-SHA256 with a secret key, as 64 hex chars.
// One-way: the address cannot be read back from the hash. The key (EMAIL_HASH_KEY) makes it a keyed hash, so someone
// with only a copy of the database cannot test a list of known addresses against it.
// The key must never change once accounts exist: every stored hash would stop matching and nobody could sign in.
@Component
public class EmailHasher {

    private static final String ALGORITHM = "HmacSHA256";
    private static final int MIN_KEY_BYTES = 32;

    private final SecretKeySpec key;

    public EmailHasher(@Value("${identity.email-hash-key}") String secret) {
        byte[] bytes = secret.getBytes(StandardCharsets.UTF_8);
        if (bytes.length < MIN_KEY_BYTES) {
            throw new IllegalStateException("identity.email-hash-key must be at least " + MIN_KEY_BYTES + " bytes");
        }
        this.key = new SecretKeySpec(bytes, ALGORITHM);
    }

    // "  Aykut@Example.com " and "aykut@example.com" are one account: trimmed and lower-cased before hashing
    public static String normalize(String email) {
        return email == null ? "" : email.trim().toLowerCase(Locale.ROOT);
    }

    public String hash(String email) {
        try {
            Mac mac = Mac.getInstance(ALGORITHM);
            mac.init(key);
            return HexFormat.of().formatHex(mac.doFinal(normalize(email).getBytes(StandardCharsets.UTF_8)));
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException("HmacSHA256 not available", e);
        }
    }
}
