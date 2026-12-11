package com.ainvest.identity.domain.service;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class EmailHasherTest {

    private final EmailHasher hasher = new EmailHasher("test-only-email-hash-key-that-is-at-least-32-bytes");

    @Test
    void hash_IsHexOf64Chars_AndDoesNotContainTheAddress() {
        String hash = hasher.hash("aykut@example.com");

        assertTrue(hash.matches("[0-9a-f]{64}"));
        assertFalse(hash.contains("aykut"));
    }

    @Test
    void hash_IgnoresCaseAndSurroundingSpaces() {
        assertEquals(hasher.hash("aykut@example.com"), hasher.hash("  Aykut@Example.COM "));
    }

    @Test
    void hash_DependsOnTheKey() {
        EmailHasher other = new EmailHasher("another-test-only-key-that-is-at-least-32-bytes!!");

        assertNotEquals(hasher.hash("aykut@example.com"), other.hash("aykut@example.com"));
    }

    @Test
    void shortKey_IsRejectedAtStartup() {
        assertThrows(IllegalStateException.class, () -> new EmailHasher("too-short"));
    }
}
