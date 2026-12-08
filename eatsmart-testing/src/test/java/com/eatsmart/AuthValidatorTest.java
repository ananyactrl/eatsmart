package com.eatsmart;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

@DisplayName("AuthValidator — Authentication module")
class AuthValidatorTest {

    private final AuthValidator v = new AuthValidator();

    @ParameterizedTest
    @ValueSource(strings = {
            "test@example.com",
            "user.name+tag@sub.domain.com",
            "a@b.co"
    })
    @DisplayName("valid emails accepted")
    void validEmails(String email) {
        assertTrue(v.isValidEmail(email));
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "plainaddress",
            "no-at.com",
            "a@b",
            "a@b.c",
            "@no-local.com",
            "spaces in@email.com"
    })
    @DisplayName("malformed emails rejected")
    void invalidEmails(String email) {
        assertFalse(v.isValidEmail(email));
    }

    @Test
    void nullAndEmptyEmailRejected() {
        assertFalse(v.isValidEmail(null));
        assertFalse(v.isValidEmail(""));
        assertFalse(v.isValidEmail("   "));
    }

    @Test
    void emailIsTrimmed() {
        assertTrue(v.isValidEmail("  test@example.com  "));
    }

    @ParameterizedTest
    @ValueSource(strings = {"Passw0rd", "Abcdefg1", "MyP4ssword"})
    @DisplayName("strong passwords accepted")
    void validPasswords(String pw) {
        assertTrue(v.isValidPassword(pw));
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "password",   // no upper, no digit
            "PASSWORD1",  // no lower
            "Password",   // no digit
            "Pass1",      // too short
            "12345678"    // no letters
    })
    @DisplayName("weak passwords rejected")
    void invalidPasswords(String pw) {
        assertFalse(v.isValidPassword(pw));
    }

    @Test
    void nullPasswordRejected() {
        assertFalse(v.isValidPassword(null));
    }

    @ParameterizedTest(name = "\"{0}\" -> {1}")
    @CsvSource({
            "abc, Weak",
            "weakpass, Weak",
            "Password1, Medium",
            "Password123!, Strong",
            "Abcd1234efgh, Strong"
    })
    void passwordStrengthLabels(String pw, String expected) {
        assertEquals(expected, v.passwordStrength(pw));
    }

    @Test
    void emptyPasswordStrengthIsWeak() {
        assertEquals("Weak", v.passwordStrength(""));
        assertEquals("Weak", v.passwordStrength(null));
    }

    @Test
    void passwordsMatchWhenIdentical() {
        assertTrue(v.passwordsMatch("Passw0rd", "Passw0rd"));
    }

    @Test
    void passwordsDoNotMatch() {
        assertFalse(v.passwordsMatch("Passw0rd", "Passw1rd"));
        assertFalse(v.passwordsMatch(null, "x"));
        assertFalse(v.passwordsMatch("x", null));
    }
}
