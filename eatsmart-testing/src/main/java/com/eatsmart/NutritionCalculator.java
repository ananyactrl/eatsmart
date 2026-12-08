package com.eatsmart;

/**
 * NutritionCalculator — core business logic of the EatSmartly "Health Profile" module.
 *
 * <p>This is a Java port of the nutrition math implemented in the Flutter app
 * ({@code lib/models/health_profile.dart}). It computes Basal Metabolic Rate,
 * Total Daily Energy Expenditure, a calorie target adjusted for the user's goal,
 * the recommended macronutrient split, and Body Mass Index.</p>
 *
 * <p>Formulas:</p>
 * <ul>
 *   <li>BMR  — Mifflin-St Jeor equation</li>
 *   <li>TDEE — BMR &times; activity multiplier</li>
 *   <li>BMI  — weight(kg) / height(m)^2</li>
 * </ul>
 *
 * <p>Unlike the original Dart code (which silently returned null on bad input),
 * this version validates its inputs and throws {@link IllegalArgumentException},
 * so invalid data is caught instead of producing a misleading result.</p>
 */
public class NutritionCalculator {

    /** Macronutrient split, grams per day. */
    public static class Macros {
        public final double proteinG;
        public final double fatG;
        public final double carbsG;

        public Macros(double proteinG, double fatG, double carbsG) {
            this.proteinG = proteinG;
            this.fatG = fatG;
            this.carbsG = carbsG;
        }
    }

    /**
     * Basal Metabolic Rate using the Mifflin-St Jeor equation.
     *
     * @param age       age in years (must be &gt; 0)
     * @param gender    "male" or "female" (anything other than "male" is treated as female)
     * @param weightKg  body weight in kg (must be &gt; 0)
     * @param heightCm  height in cm (must be &gt; 0)
     * @return BMR in kcal/day
     * @throws IllegalArgumentException if any numeric input is not positive, or gender is null
     */
    public double calculateBMR(int age, String gender, double weightKg, double heightCm) {
        if (gender == null) {
            throw new IllegalArgumentException("gender must not be null");
        }
        if (age <= 0) {
            throw new IllegalArgumentException("age must be positive");
        }
        if (weightKg <= 0) {
            throw new IllegalArgumentException("weight must be positive");
        }
        if (heightCm <= 0) {
            throw new IllegalArgumentException("height must be positive");
        }

        double base = (10 * weightKg) + (6.25 * heightCm) - (5 * age);
        if (gender.equalsIgnoreCase("male")) {
            return base + 5;
        } else {
            return base - 161;
        }
    }

    /**
     * Total Daily Energy Expenditure = BMR &times; activity multiplier.
     *
     * @param bmr           basal metabolic rate (must be &gt; 0)
     * @param activityLevel one of sedentary/light/moderate/active/very_active;
     *                      an unknown value falls back to "moderate" (1.55)
     * @return TDEE in kcal/day
     * @throws IllegalArgumentException if bmr is not positive or activityLevel is null
     */
    public double calculateTDEE(double bmr, String activityLevel) {
        if (bmr <= 0) {
            throw new IllegalArgumentException("bmr must be positive");
        }
        if (activityLevel == null) {
            throw new IllegalArgumentException("activityLevel must not be null");
        }

        double multiplier;
        switch (activityLevel) {
            case "sedentary":
                multiplier = 1.2;
                break;
            case "light":
                multiplier = 1.375;
                break;
            case "moderate":
                multiplier = 1.55;
                break;
            case "active":
                multiplier = 1.725;
                break;
            case "very_active":
                multiplier = 1.9;
                break;
            default:
                multiplier = 1.55;
        }
        return bmr * multiplier;
    }

    /**
     * Daily calorie target adjusted for the user's health goal.
     *
     * @param tdee       total daily energy expenditure (must be &gt; 0)
     * @param healthGoal e.g. lose_weight, build_muscle, gain_weight, maintain
     * @return adjusted calorie target in kcal/day
     * @throws IllegalArgumentException if tdee is not positive or healthGoal is null
     */
    public double calculateTargetCalories(double tdee, String healthGoal) {
        if (tdee <= 0) {
            throw new IllegalArgumentException("tdee must be positive");
        }
        if (healthGoal == null) {
            throw new IllegalArgumentException("healthGoal must not be null");
        }

        switch (healthGoal) {
            case "lose_weight":
            case "lose_fat":
                return tdee - 300;
            case "build_muscle":
            case "gain_muscle":
                return tdee + 200;
            case "gain_weight":
            case "bulk":
                return tdee + 400;
            default: // maintain, recomp, manage_condition
                return tdee;
        }
    }

    /**
     * Recommended macronutrient split for the target calories and goal.
     *
     * <p>Protein is goal-weighted (g per kg body weight), fat is fixed at 25% of
     * calories, and carbohydrates fill the remainder. Carbs are clamped at zero so
     * an aggressive protein target can never yield a negative carb figure — this
     * fixes a defect present in the original Dart implementation.</p>
     *
     * @param targetCalories daily calorie target (must be &gt; 0)
     * @param weightKg       body weight in kg (must be &gt; 0)
     * @param healthGoal     health goal (must not be null)
     * @return macro split in grams
     * @throws IllegalArgumentException on invalid input
     */
    public Macros calculateMacros(double targetCalories, double weightKg, String healthGoal) {
        if (targetCalories <= 0) {
            throw new IllegalArgumentException("targetCalories must be positive");
        }
        if (weightKg <= 0) {
            throw new IllegalArgumentException("weight must be positive");
        }
        if (healthGoal == null) {
            throw new IllegalArgumentException("healthGoal must not be null");
        }

        double proteinMultiplier;
        switch (healthGoal) {
            case "lose_weight":
            case "lose_fat":
                proteinMultiplier = 2.2;
                break;
            case "build_muscle":
            case "gain_muscle":
                proteinMultiplier = 2.0;
                break;
            case "gain_weight":
            case "bulk":
                proteinMultiplier = 1.8;
                break;
            default:
                proteinMultiplier = 1.6;
        }

        double proteinG = weightKg * proteinMultiplier;
        double fatG = targetCalories * 0.25 / 9.0;

        double proteinCalories = proteinG * 4;
        double fatCalories = fatG * 9;
        double carbsG = (targetCalories - proteinCalories - fatCalories) / 4.0;
        if (carbsG < 0) {
            carbsG = 0; // never report negative carbohydrates
        }

        return new Macros(proteinG, fatG, carbsG);
    }

    /**
     * Body Mass Index = weight(kg) / height(m)^2, rounded to one decimal.
     *
     * @param weightKg body weight in kg (must be &gt; 0)
     * @param heightCm height in cm (must be &gt; 0)
     * @return BMI value
     * @throws IllegalArgumentException if weight or height is not positive
     */
    public double calculateBMI(double weightKg, double heightCm) {
        if (weightKg <= 0) {
            throw new IllegalArgumentException("weight must be positive");
        }
        if (heightCm <= 0) {
            throw new IllegalArgumentException("height must be positive");
        }
        double heightM = heightCm / 100.0;
        double bmi = weightKg / (heightM * heightM);
        return Math.round(bmi * 10.0) / 10.0;
    }

    /**
     * WHO weight category for a BMI value.
     *
     * @param bmi body mass index (must be &gt; 0)
     * @return "Underweight", "Normal", "Overweight" or "Obese"
     * @throws IllegalArgumentException if bmi is not positive
     */
    public String bmiCategory(double bmi) {
        if (bmi <= 0) {
            throw new IllegalArgumentException("bmi must be positive");
        }
        if (bmi < 18.5) {
            return "Underweight";
        } else if (bmi < 25.0) {
            return "Normal";
        } else if (bmi < 30.0) {
            return "Overweight";
        } else {
            return "Obese";
        }
    }
}
