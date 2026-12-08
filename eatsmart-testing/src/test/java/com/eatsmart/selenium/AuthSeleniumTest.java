package com.eatsmart.selenium;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Selenium UI automation for the EatSmartly Authentication module
 * (Practical 05). Automates login and registration test cases against the
 * EatSmartly auth page served locally.
 *
 * <p>Run with: a local web server on the page's base URL, then
 * {@code gradle seleniumTest}. Override the URL with
 * {@code -Dweb.base=http://localhost:8000}.</p>
 */
@Tag("selenium")
@DisplayName("Selenium — Authentication UI automation")
class AuthSeleniumTest {

    private static WebDriver driver;
    private static WebDriverWait wait;
    private static String baseUrl;

    @BeforeAll
    static void setUp() {
        baseUrl = System.getProperty("web.base", "http://localhost:8000") + "/login.html";
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless=new", "--no-sandbox", "--disable-gpu",
                "--window-size=1280,900", "--disable-dev-shm-usage");
        driver = new ChromeDriver(options);
        wait = new WebDriverWait(driver, Duration.ofSeconds(10));
    }

    @AfterAll
    static void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    @BeforeEach
    void open() {
        driver.get(baseUrl);
    }

    private void type(String id, String text) {
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(By.id(id)));
        el.clear();
        el.sendKeys(text);
    }

    private String messageOf(String msgId) {
        return wait.until(ExpectedConditions.visibilityOfElementLocated(By.id(msgId))).getText();
    }

    @Test
    @DisplayName("ATC01 valid credentials sign in successfully")
    void loginSuccess() {
        type("login-email", "demo@eatsmartly.com");
        type("login-password", "Demo1234");
        driver.findElement(By.id("login-submit")).click();
        String msg = messageOf("login-msg");
        assertTrue(msg.contains("Welcome back"), "Expected success message but got: " + msg);
    }

    @Test
    @DisplayName("ATC02 malformed email is rejected")
    void loginInvalidEmail() {
        type("login-email", "not-an-email");
        type("login-password", "Demo1234");
        driver.findElement(By.id("login-submit")).click();
        String msg = messageOf("login-msg");
        assertTrue(msg.toLowerCase().contains("valid email"), "Got: " + msg);
    }

    @Test
    @DisplayName("ATC03 wrong password is rejected")
    void loginWrongPassword() {
        type("login-email", "demo@eatsmartly.com");
        type("login-password", "WrongPass9");
        driver.findElement(By.id("login-submit")).click();
        String msg = messageOf("login-msg");
        assertTrue(msg.contains("Invalid email or password"), "Got: " + msg);
    }

    @Test
    @DisplayName("ATC04 registration with valid data succeeds")
    void registerSuccess() {
        driver.findElement(By.id("tab-register")).click();
        type("reg-name", "Ananya");
        type("reg-email", "ananya@example.com");
        type("reg-password", "Secret123");
        type("reg-confirm", "Secret123");
        driver.findElement(By.id("reg-submit")).click();
        String msg = messageOf("reg-msg");
        assertTrue(msg.contains("Account created"), "Got: " + msg);
    }

    @Test
    @DisplayName("ATC05 registration blocks mismatched passwords")
    void registerPasswordMismatch() {
        driver.findElement(By.id("tab-register")).click();
        type("reg-name", "Ananya");
        type("reg-email", "ananya@example.com");
        type("reg-password", "Secret123");
        type("reg-confirm", "Secret999");
        driver.findElement(By.id("reg-submit")).click();
        String msg = messageOf("reg-msg");
        assertTrue(msg.contains("do not match"), "Got: " + msg);
    }

    @Test
    @DisplayName("ATC06 registration enforces password policy")
    void registerWeakPassword() {
        driver.findElement(By.id("tab-register")).click();
        type("reg-name", "Ananya");
        type("reg-email", "ananya@example.com");
        type("reg-password", "weak");
        type("reg-confirm", "weak");
        driver.findElement(By.id("reg-submit")).click();
        String msg = messageOf("reg-msg");
        assertTrue(msg.toLowerCase().contains("8+"), "Got: " + msg);
    }
}
