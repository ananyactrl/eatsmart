package com.eatsmart;

/**
 * NutriScoreCalculator — core business logic of the EatSmartly "Food Analysis" module.
 *
 * <p>The Flutter app receives a {@code healthScore}, {@code verdict} and
 * {@code riskLevel} from the backend for each scanned product
 * ({@code lib/models/food_analysis.dart}). This class implements that scoring
 * locally using a simplified, Nutri-Score-style model based on four
 * per-100g nutrition facts: energy, sugars, saturated fat and salt.</p>
 *
 * <p>Higher negative-nutrient content lowers the 0–100 health score. The score
 * maps to a letter grade (A–E), a traffic-light risk level and a plain-language
 * verdict that the UI displays.</p>
 */
public class NutriScoreCalculator {

    /** Result of scoring a product. */
    public static class ScoreResult {
        public final int healthScore; // 0..100
        public final char grade;       // A..E
        public final String riskLevel; // low | medium | high
        public final String verdict;   // human-readable

        public ScoreResult(int healthScore, char grade, String riskLevel, String verdict) {
            this.healthScore = healthScore;
            this.grade = grade;
            this.riskLevel = riskLevel;
            this.verdict = verdict;
        }
    }

    /**
     * Compute a 0–100 health score from per-100g nutrition facts.
     *
     * @param energyKcal energy per 100g (kcal, &ge; 0)
     * @param sugarsG    sugars per 100g (g, &ge; 0)
     * @param satFatG    saturated fat per 100g (g, &ge; 0)
     * @param saltG      salt per 100g (g, &ge; 0)
     * @return score clamped to the range 0..100
     * @throws IllegalArgumentException if any value is negative
     */
    public int healthScore(double energyKcal, double sugarsG, double satFatG, double saltG) {
        if (energyKcal < 0 || sugarsG < 0 || satFatG < 0 || saltG < 0) {
            throw new IllegalArgumentException("nutrition values must not be negative");
        }

        double penalty = 0;
        penalty += energyKcal / 20.0;   // ~500 kcal -> 25 pts
        penalty += sugarsG * 2.0;        // sugar is weighted heavily
        penalty += satFatG * 3.0;        // saturated fat weighted most
        penalty += saltG * 10.0;         // salt per 100g is small but potent

        int score = (int) Math.round(100 - penalty);
        if (score < 0) {
            score = 0;
        } else if (score > 100) {
            score = 100;
        }
        return score;
    }

    /**
     * Letter grade for a 0–100 health score.
     *
     * @param score health score (0..100)
     * @return 'A' (best) .. 'E' (worst)
     * @throws IllegalArgumentException if score is out of range
     */
    public char grade(int score) {
        if (score < 0 || score > 100) {
            throw new IllegalArgumentException("score must be between 0 and 100");
        }
        if (score >= 80) {
            return 'A';
        } else if (score >= 60) {
            return 'B';
        } else if (score >= 40) {
            return 'C';
        } else if (score >= 20) {
            return 'D';
        } else {
            return 'E';
        }
    }

    /**
     * Traffic-light risk level for a health score.
     *
     * @param score health score (0..100)
     * @return "low", "medium" or "high"
     * @throws IllegalArgumentException if score is out of range
     */
    public String riskLevel(int score) {
        if (score < 0 || score > 100) {
            throw new IllegalArgumentException("score must be between 0 and 100");
        }
        if (score >= 60) {
            return "low";
        } else if (score >= 30) {
            return "medium";
        } else {
            return "high";
        }
    }

    /**
     * Full analysis for a product from its per-100g nutrition facts.
     *
     * @return a populated {@link ScoreResult}
     * @throws IllegalArgumentException if any value is negative
     */
    public ScoreResult analyze(double energyKcal, double sugarsG, double satFatG, double saltG) {
        int score = healthScore(energyKcal, sugarsG, satFatG, saltG);
        char grade = grade(score);
        String risk = riskLevel(score);
        String verdict;
        switch (risk) {
            case "low":
                verdict = "Good choice";
                break;
            case "medium":
                verdict = "Okay in moderation";
                break;
            default:
                verdict = "Better to avoid";
        }
        return new ScoreResult(score, grade, risk, verdict);
    }
}
