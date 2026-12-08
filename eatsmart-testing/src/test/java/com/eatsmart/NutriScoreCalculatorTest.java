package com.eatsmart;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertAll;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

@DisplayName("NutriScoreCalculator — Food Analysis module")
class NutriScoreCalculatorTest {

    private final NutriScoreCalculator calc = new NutriScoreCalculator();

    @Test
    @DisplayName("Healthy product scores high")
    void healthyProduct() {
        int score = calc.healthScore(50, 2, 0.5, 0.1);
        assertEquals(91, score);
    }

    @Test
    @DisplayName("Very unhealthy product clamps to 0")
    void unhealthyClampsToZero() {
        assertEquals(0, calc.healthScore(500, 40, 20, 2));
    }

    @Test
    @DisplayName("Water (all zeros) scores 100")
    void allZerosIsHundred() {
        assertEquals(100, calc.healthScore(0, 0, 0, 0));
    }

    @Test
    @DisplayName("Negative nutrition value rejected")
    void negativeRejected() {
        assertThrows(IllegalArgumentException.class, () -> calc.healthScore(-1, 0, 0, 0));
        assertThrows(IllegalArgumentException.class, () -> calc.healthScore(0, -1, 0, 0));
        assertThrows(IllegalArgumentException.class, () -> calc.healthScore(0, 0, -1, 0));
        assertThrows(IllegalArgumentException.class, () -> calc.healthScore(0, 0, 0, -1));
    }

    @ParameterizedTest(name = "score {0} -> grade {1}")
    @CsvSource({
            "100, A", "80, A",
            "79, B", "60, B",
            "59, C", "40, C",
            "39, D", "20, D",
            "19, E", "0, E"
    })
    void gradeBoundaries(int score, char expected) {
        assertEquals(expected, calc.grade(score));
    }

    @ParameterizedTest(name = "score {0} -> risk {1}")
    @CsvSource({
            "60, low",
            "59, medium",
            "30, medium",
            "29, high",
            "0, high"
    })
    void riskBoundaries(int score, String expected) {
        assertEquals(expected, calc.riskLevel(score));
    }

    @Test
    void gradeOutOfRangeRejected() {
        assertThrows(IllegalArgumentException.class, () -> calc.grade(101));
        assertThrows(IllegalArgumentException.class, () -> calc.grade(-1));
    }

    @Test
    void riskOutOfRangeRejected() {
        assertThrows(IllegalArgumentException.class, () -> calc.riskLevel(101));
    }

    @Test
    @DisplayName("analyze() of a healthy product")
    void analyzeHealthy() {
        NutriScoreCalculator.ScoreResult r = calc.analyze(50, 2, 0.5, 0.1);
        assertAll(
                () -> assertEquals(91, r.healthScore),
                () -> assertEquals('A', r.grade),
                () -> assertEquals("low", r.riskLevel),
                () -> assertEquals("Good choice", r.verdict)
        );
    }

    @Test
    @DisplayName("analyze() of a moderate product")
    void analyzeModerate() {
        NutriScoreCalculator.ScoreResult r = calc.analyze(250, 10, 3, 0.5);
        assertAll(
                () -> assertEquals(54, r.healthScore),
                () -> assertEquals('C', r.grade),
                () -> assertEquals("medium", r.riskLevel),
                () -> assertEquals("Okay in moderation", r.verdict)
        );
    }

    @Test
    @DisplayName("analyze() of an unhealthy product")
    void analyzeUnhealthy() {
        NutriScoreCalculator.ScoreResult r = calc.analyze(500, 40, 20, 2);
        assertAll(
                () -> assertEquals(0, r.healthScore),
                () -> assertEquals('E', r.grade),
                () -> assertEquals("high", r.riskLevel),
                () -> assertEquals("Better to avoid", r.verdict)
        );
    }
}
