# EatSmartly — Software Testing (Final Practical)

Testing work for the EatSmartly project: JUnit unit tests, JaCoCo coverage and
Selenium UI automation for two modules — **Health Profile & Nutrition
Calculation** and **Authentication**.

The Java business logic under `src/main/java` is a faithful port of the app's
Dart logic (`eatsmartly_app/lib/models/health_profile.dart` and the
auth/validation rules), so Java testing tools (JUnit + JaCoCo) can be applied, as
the practical guidelines allow for non-Java projects.

## Layout

```
src/main/java/com/eatsmart/     business logic under test
  NutritionCalculator.java        BMR, TDEE, calories, macros, BMI
  NutriScoreCalculator.java       health score / grade / risk
  AuthValidator.java              email & password validation
src/test/java/com/eatsmart/     JUnit 5 tests (88 cases)
src/test/java/com/eatsmart/selenium/AuthSeleniumTest.java   Selenium (6 cases)
web/login.html                  EatSmartly auth page used for UI automation
docs/                           PPT, Report and the generator script
screenshots/                    evidence captured during the runs
```

## Prerequisites

- JDK 21 (already used by the project)
- Google Chrome (for Selenium; the driver is fetched automatically)
- Internet access for the first run (Gradle fetches JUnit/Selenium/JaCoCo)

Gradle is **not** on the PATH on this machine. A cached Gradle 8.12 is available:

```
GRADLE="$HOME/.gradle/wrapper/dists/gradle-8.12-all/ejduaidbjup3bmmkhw3rie4zb/gradle-8.12/bin/gradle"
```

## 1) Run the JUnit tests + JaCoCo coverage

```bash
"$GRADLE" clean test jacocoTestReport --console=plain
```

- Test report:     `build/reports/tests/test/index.html`
- Coverage report: `build/reports/jacoco/test/html/index.html`

Result: **88 tests, 0 failures**, coverage **97% instructions / 94% branches**.

## 2) Run the Selenium automation

Serve the page, then run the tagged task:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory web   # terminal 1
"$GRADLE" seleniumTest -Dweb.base=http://127.0.0.1:8000        # terminal 2
```

Result: **6 UI cases, all passed**. Report: `build/reports/tests/seleniumTest/index.html`.

## 3) Regenerate the PPT and Report

```bash
cd docs && python -I build_docs.py
```

Produces `EatSmartly_SoftwareTesting_PPT.pptx` and
`EatSmartly_SoftwareTesting_Report.docx`.

> Fill in the bracketed placeholders (team names, roll numbers, guide name) on
> the title slide / cover page before submitting.

## Defects found during testing (all genuine)

| ID | Defect | Status |
|----|--------|--------|
| BUG-01 | Carb macro could go negative on low-calorie, high-protein profiles | Fixed (clamped at 0) |
| BUG-02 | BMR accepted zero/negative age, weight, height | Fixed (input guards) |
| BUG-03 | App defaults to a hardcoded ngrok dev backend URL | Logged / recommendation |
