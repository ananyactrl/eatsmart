package com.eatsmart;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertAll;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@DisplayName("NutritionCalculator — Health Profile module")
class NutritionCalculatorTest {

    private static final double EPS = 0.01;
    private final NutritionCalculator calc = new NutritionCalculator();

    @Nested
    @DisplayName("BMR (Mifflin-St Jeor)")
    class Bmr {
        @Test
        @DisplayName("TC01 male BMR is correct")
        void maleBmr() {
            // 10*70 + 6.25*175 - 5*25 + 5
            assertEquals(1673.75, calc.calculateBMR(25, "male", 70, 175), EPS);
        }

        @Test
        @DisplayName("TC02 female BMR is correct")
        void femaleBmr() {
            // 10*60 + 6.25*165 - 5*30 - 161
            assertEquals(1320.25, calc.calculateBMR(30, "female", 60, 165), EPS);
        }

        @Test
        @DisplayName("TC03 gender is case-insensitive")
        void genderCaseInsensitive() {
            assertEquals(calc.calculateBMR(25, "male", 70, 175),
                    calc.calculateBMR(25, "MALE", 70, 175), EPS);
        }

        @Test
        @DisplayName("TC04 unknown gender treated as female")
        void unknownGenderIsFemale() {
            assertEquals(calc.calculateBMR(30, "female", 60, 165),
                    calc.calculateBMR(30, "other", 60, 165), EPS);
        }

        @Test
        @DisplayName("TC05 negative age rejected")
        void negativeAgeRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateBMR(-1, "male", 70, 175));
        }

        @Test
        @DisplayName("TC06 zero weight rejected")
        void zeroWeightRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateBMR(25, "male", 0, 175));
        }

        @Test
        @DisplayName("TC07 negative height rejected")
        void negativeHeightRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateBMR(25, "male", 70, -175));
        }

        @Test
        @DisplayName("TC08 null gender rejected")
        void nullGenderRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateBMR(25, null, 70, 175));
        }
    }

    @Nested
    @DisplayName("TDEE (activity multiplier)")
    class Tdee {
        @Test
        void sedentary() {
            assertEquals(1200, calc.calculateTDEE(1000, "sedentary"), EPS);
        }

        @Test
        void light() {
            assertEquals(1375, calc.calculateTDEE(1000, "light"), EPS);
        }

        @Test
        void moderate() {
            assertEquals(1550, calc.calculateTDEE(1000, "moderate"), EPS);
        }

        @Test
        void active() {
            assertEquals(1725, calc.calculateTDEE(1000, "active"), EPS);
        }

        @Test
        void veryActive() {
            assertEquals(1900, calc.calculateTDEE(1000, "very_active"), EPS);
        }

        @Test
        @DisplayName("unknown activity falls back to moderate")
        void unknownFallsBack() {
            assertEquals(1550, calc.calculateTDEE(1000, "couch_potato"), EPS);
        }

        @Test
        void nonPositiveBmrRejected() {
            assertThrows(IllegalArgumentException.class, () -> calc.calculateTDEE(0, "active"));
        }

        @Test
        void nullActivityRejected() {
            assertThrows(IllegalArgumentException.class, () -> calc.calculateTDEE(1000, null));
        }
    }

    @Nested
    @DisplayName("Target calories (goal adjustment)")
    class TargetCalories {
        @Test
        void loseWeightSubtracts300() {
            assertEquals(1700, calc.calculateTargetCalories(2000, "lose_weight"), EPS);
        }

        @Test
        void buildMuscleAdds200() {
            assertEquals(2200, calc.calculateTargetCalories(2000, "build_muscle"), EPS);
        }

        @Test
        void gainWeightAdds400() {
            assertEquals(2400, calc.calculateTargetCalories(2000, "gain_weight"), EPS);
        }

        @Test
        void maintainUnchanged() {
            assertEquals(2000, calc.calculateTargetCalories(2000, "maintain"), EPS);
        }

        @Test
        void nonPositiveTdeeRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateTargetCalories(-1, "maintain"));
        }

        @Test
        void nullGoalRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateTargetCalories(2000, null));
        }
    }

    @Nested
    @DisplayName("Macros")
    class MacrosTests {
        @Test
        @DisplayName("maintain split sums back to target calories")
        void maintainSplit() {
            NutritionCalculator.Macros m = calc.calculateMacros(2000, 70, "maintain");
            assertAll(
                    () -> assertEquals(112.0, m.proteinG, EPS),   // 70 * 1.6
                    () -> assertEquals(55.56, m.fatG, 0.1),        // 2000*0.25/9
                    () -> assertEquals(263.0, m.carbsG, 0.5)       // remainder / 4
            );
        }

        @Test
        @DisplayName("BUG FIX: carbs never go negative")
        void carbsClampedAtZero() {
            // aggressive protein goal on low calories would otherwise be negative
            NutritionCalculator.Macros m = calc.calculateMacros(1000, 100, "lose_weight");
            assertEquals(0.0, m.carbsG, EPS);
        }

        @Test
        void invalidCaloriesRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateMacros(0, 70, "maintain"));
        }

        @Test
        void invalidWeightRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateMacros(2000, 0, "maintain"));
        }

        @Test
        void nullGoalRejected() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.calculateMacros(2000, 70, null));
        }
    }

    @Nested
    @DisplayName("BMI")
    class Bmi {
        @Test
        void bmiValue() {
            assertEquals(22.9, calc.calculateBMI(70, 175), EPS);
        }

        @Test
        void underweight() {
            assertEquals("Underweight", calc.bmiCategory(calc.calculateBMI(50, 175)));
        }

        @Test
        void normal() {
            assertEquals("Normal", calc.bmiCategory(calc.calculateBMI(70, 175)));
        }

        @Test
        void overweight() {
            assertEquals("Overweight", calc.bmiCategory(calc.calculateBMI(80, 175)));
        }

        @Test
        void obese() {
            assertEquals("Obese", calc.bmiCategory(calc.calculateBMI(95, 175)));
        }

        @Test
        void boundaryNormalAt18_5() {
            assertEquals("Normal", calc.bmiCategory(18.5));
        }

        @Test
        void invalidWeightRejected() {
            assertThrows(IllegalArgumentException.class, () -> calc.calculateBMI(-70, 175));
        }

        @Test
        void invalidBmiRejected() {
            assertThrows(IllegalArgumentException.class, () -> calc.bmiCategory(0));
        }
    }

    @Test
    @DisplayName("End-to-end: profile for a 25yo male, moderate, build muscle")
    void endToEnd() {
        double bmr = calc.calculateBMR(25, "male", 70, 175);
        double tdee = calc.calculateTDEE(bmr, "moderate");
        double target = calc.calculateTargetCalories(tdee, "build_muscle");
        assertTrue(target > tdee, "muscle-building target should exceed TDEE");
    }
}
