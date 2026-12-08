package com.eatsmart;

import java.util.regex.Pattern;

/**
 * AuthValidator — input-validation business logic for the EatSmartly
 * "Authentication" module (login &amp; sign-up screens of the Flutter app and
 * the sign-up form on the website).
 *
 * <p>Firebase enforces its own rules server-side; this class mirrors the
 * client-side checks the UI performs before a request is sent, so the same
 * rules can be unit-tested in isolation.</p>
 */
public class AuthValidator {

    private static final Pattern EMAIL_PATTERN =
            Pattern.compile("^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$");

    /**
     * Validate an email address.
     *
     * @param email the address to check (may be null)
     * @return true if the address is well-formed
     */
    public boolean isValidEmail(String email) {
        if (email == null) {
            return false;
        }
        String trimmed = email.trim();
        if (trimmed.isEmpty()) {
            return false;
        }
        return EMAIL_PATTERN.matcher(trimmed).matches();
    }

    /**
     * Check whether a password meets the minimum policy:
     * at least 8 characters, with an uppercase letter, a lowercase letter
     * and a digit.
     *
     * @param password the password (may be null)
     * @return true if the password is acceptable
     */
    public boolean isValidPassword(String password) {
        if (password == null || password.length() < 8) {
            return false;
        }
        boolean hasUpper = false;
        boolean hasLower = false;
        boolean hasDigit = false;
        for (int i = 0; i < password.length(); i++) {
            char c = password.charAt(i);
            if (Character.isUpperCase(c)) {
                hasUpper = true;
            } else if (Character.isLowerCase(c)) {
                hasLower = true;
            } else if (Character.isDigit(c)) {
                hasDigit = true;
            }
        }
        return hasUpper && hasLower && hasDigit;
    }

    /**
     * Qualitative password strength label.
     *
     * @param password the password (may be null)
     * @return "Weak", "Medium" or "Strong"
     */
    public String passwordStrength(String password) {
        if (password == null || password.isEmpty()) {
            return "Weak";
        }
        int score = 0;
        if (password.length() >= 8) {
            score++;
        }
        if (password.length() >= 12) {
            score++;
        }
        if (password.matches(".*[A-Z].*") && password.matches(".*[a-z].*")) {
            score++;
        }
        if (password.matches(".*\\d.*")) {
            score++;
        }
        if (password.matches(".*[^A-Za-z0-9].*")) {
            score++;
        }

        if (score <= 2) {
            return "Weak";
        } else if (score <= 3) {
            return "Medium";
        } else {
            return "Strong";
        }
    }

    /**
     * Confirm that two password entries match (sign-up "confirm password").
     *
     * @param password        the password
     * @param confirmPassword the confirmation entry
     * @return true if both are non-null and identical
     */
    public boolean passwordsMatch(String password, String confirmPassword) {
        if (password == null || confirmPassword == null) {
            return false;
        }
        return password.equals(confirmPassword);
    }
}
