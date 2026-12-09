# EatSmartly — Software Testing Practical
## Presentation & Viva Guide (read this to learn + present)

You have **no prior idea of this subject** — that's fine. This guide tells you, in order:
1. What the subject is, in plain words
2. What we actually did on your project
3. A slide-by-slide script (what to *say*)
4. The live demo steps (things that will **not** fail)
5. Every likely viva question + the answer to give
6. What to do if something breaks on the day

---

## PART 0 — Before the exam (do these ONCE)

- [x] **Names are filled in** — Ananya Singh (202301100050) & Amisha Singh (202301100041), guide Prof. Shweta Rane, MIT Academy of Engineering, Alandi, Pune, Software Testing Lab (2310411L). *Just double-check the spelling/roll digits on the cover once.*
- [ ] **Print the report** (`EatSmartly_SoftwareTesting_Report.docx`) if a hard copy is required.
- [ ] **One practice run** of `gradle test jacocoTestReport` and `gradle seleniumTest` so everything is downloaded/cached and fast on the day.
- [ ] **Log into the app once** on the phone/emulator and stay logged in (login needs internet; after that the Nutrition demo works offline).

**What you actually submit / show:** the **PPT**, the **report** (printed if asked), and the **live test suite** (run it if the examiner asks). This guide is your study sheet — you don't submit it.

---

## PART A — What "Software Testing" is (say this if asked "what is your subject about?")

> "Software testing is the process of checking that software works correctly and finding bugs *before* real users do. In this practical we applied standard testing techniques — manual testing, unit testing, code-coverage measurement and automation testing — to our own project, EatSmartly."

Four techniques we used (remember these four words): **Manual, JUnit, JaCoCo, Selenium.**

| Technique | One-line meaning |
|-----------|------------------|
| **Manual testing** | A human tries inputs by hand and records pass/fail in a table. |
| **JUnit (unit testing)** | Small automated tests that check one function's logic at a time. |
| **JaCoCo (code coverage)** | Measures *what %* of the code our tests actually ran. |
| **Selenium (automation)** | A script that drives a UI automatically (types, clicks) and checks the result. |

---

## PART B — What we did on *your* project (the story to tell)

- **App:** EatSmartly — scan a packaged food, get a health verdict, a 0–100 score, and healthier alternatives. A personal Health Profile tailors calorie/macro advice.
- **We chose 2 modules to test** (the practical asks for 2):
  1. **Health Profile / Nutrition** — the math: BMR, TDEE, daily calories, protein/fat/carb split, BMI.
  2. **Authentication** — login/sign-up rules: valid email, strong password, confirm-password match.
- **Important adaptation (know this cold):** the app is written in **Flutter/Dart**. JUnit and JaCoCo are **Java** tools, and Selenium automates **web pages**. The lab *explicitly allows non-Java teams to port their logic to Java*. So:
  - We **ported the app's exact calculation logic to Java** and unit-tested that with JUnit + JaCoCo.
  - For Selenium we built a **small web page that mirrors the app's login** (because Selenium can't open a Flutter app), and automated that.
  - The logic is **identical** to the app's — we only changed the language/surface so the standard tools apply.

### Results (all real — memorise the numbers)
| Metric | Number |
|--------|--------|
| Manual test cases | **14** (all pass) |
| JUnit test cases | **88** (0 failures) |
| Code coverage (JaCoCo) | **97% instructions, 94% branches, 100% methods** |
| Selenium automated cases | **6** (all pass) |
| Real bugs found | **3** — 2 fixed, 1 logged |

### The 3 real bugs (the examiner loves this part)
- **BUG-01** — carbohydrate grams could go **negative** for a low-calorie, high-protein profile → we **clamped it at 0**.
- **BUG-02** — the BMR function accepted **zero/negative** age, weight or height → we added **guards to reject** them.
- **BUG-03** — the app defaults to a **hardcoded dev server URL** that can go offline → **logged** with a recommendation (use a configurable URL). *(These were genuine — we did not plant fake bugs.)*

---

## PART C — Slide-by-slide script (≈8–10 min of talking)

Keep each to 2–4 sentences. This maps to the PPT.

1. **Title** — "Our project is EatSmartly, and this is our Software Testing practical. I'll cover the modules we tested, how we tested them, the coverage we achieved, and the bugs we found."
2. **Introduction** — what EatSmartly does + the tech stack (one line).
3. **Modules Selected** — "We tested two modules: Health Profile & Nutrition, and Authentication." Say why: they hold the core logic and the user-facing input validation.
4. **Test Case Design** — "We designed 14 test cases — both positive (valid input) and negative (bad input)." Point at the table.
5. **Manual Testing** — "We first ran these by hand. All passed after we fixed two defects."
6. **JUnit** — "We automated the logic tests with JUnit — 88 cases, zero failures." Show the code snippet.
7. **JaCoCo** — "JaCoCo measured how much of our code the tests covered: 97%." Point at the three cards.
8. **Selenium** — "We automated the login UI with Selenium — 6 cases, the browser drives itself." Show the snippet.
9. **Bug Reporting** — walk the 3 bugs. Stress "real, not planted."
10. **Conclusion** — "108 tests total, 100% pass after fixes, 97% coverage, 3 real bugs found. We applied black-box and white-box testing on a real app."

**Two terms to drop (sound expert):**
- **Black-box testing** = testing by input/output without looking at code (our manual + negative cases).
- **White-box testing** = testing with knowledge of the code's internals (our branch coverage via JaCoCo).

---

## PART D — Live demo

> ✅ **What works and is safe to demo:** the test suite (offline), app **login/sign-up**, and the in-app **Nutrition calculator** — all confirmed working on the emulator.
> ⚠️ **Do NOT demo barcode scanning / AI analysis** — that needs the AI backend, which is offline and can fail. (Login needs internet for Firebase; the test suite needs nothing.)

**Demo 1 — Run the whole test suite (most important):**
```
cd C:\Users\anany\projects\eatsmart\eatsmart-testing
gradle test jacocoTestReport
```
→ shows 88 tests passing. Then open the coverage report:
```
build\reports\jacoco\test\html\index.html
```
→ shows 97%.

**Demo 2 — Run the Selenium automation (browser drives itself):**
```
# terminal 1 — serve the login page
cd C:\Users\anany\projects\eatsmart\eatsmart-testing\web
python -m http.server 8000
# terminal 2 — run the automated UI tests
cd C:\Users\anany\projects\eatsmart\eatsmart-testing
gradle seleniumTest
```

**Demo 3 — The real app (the strongest moment):**
- Sign in (Authentication module — the screen we tested).
- Tap the **Nutrition** tab → it's pre-filled age 25 / weight 70 / height 175 / male / moderate → tap **Calculate**.
- The app shows **BMR 1674 · TDEE 2594 · BMI 22.9 (Normal)**.
- **Say this line:** *"The app computes BMR 1674. Our JUnit test asserts 1673.75 for the same input — identical logic. That's the module we tested, running live."* This ties the app and the testing together and is the single best thing to show.

*(The exact commands are also in `eatsmart-testing/README.md`. Real screenshots of all these screens are in `eatsmart-testing/screenshots/app/`.)*

---

## PART E — Viva Q&A (they said the viva is "based on the project")

**Concept questions**
- **Q: What is software testing?** → "Verifying software behaves correctly and finding defects before release."
- **Q: Difference between manual and automated testing?** → "Manual = a person runs cases by hand; automated = a script runs them repeatably and fast. We did both."
- **Q: What is a unit test?** → "A test of one small piece of logic in isolation — e.g. does calculateBMR return the right number."
- **Q: What is code coverage / why does 97% matter?** → "It's the percentage of code our tests actually executed. High coverage means few untested paths. We hit 97% instruction coverage with JaCoCo."
- **Q: What is black-box vs white-box testing?** → "Black-box tests behaviour without seeing code; white-box uses code structure, like covering every branch."
- **Q: Positive vs negative test case?** → "Positive = valid input should work; negative = bad input should be rejected. We wrote both."
- **Q: What is a boundary value test?** → "Testing at the edges — e.g. age = 0 or a password of exactly 8 characters — where bugs hide."
- **Q: What is regression testing?** → "Re-running tests after a change to confirm nothing broke. After fixing our bugs we re-ran everything."

**Project-specific questions**
- **Q: Which modules did you test and why?** → Health Profile (core math) and Authentication (user input validation).
- **Q: Your app is Flutter/Dart — how did you use Java tools?** → "The lab allows non-Java teams to port logic to Java. We mirrored the app's exact Dart logic in Java and tested that."
- **Q: What is this web login page in your Selenium slide? Is it your app?** → "No — it's our Selenium test target. Selenium automates web pages, so we built a page that mirrors the app's login and validation to automate it, same idea as the Java port."
- **Q: How many tests and what were the results?** → "14 manual, 88 JUnit, 6 Selenium — 108 total, all pass after fixes. 97% coverage."
- **Q: What bugs did you find?** → the 3 bugs (negative carbs, missing input validation, hardcoded URL). "Real defects, fixed and re-verified / logged."
- **Q: Did you create fake bugs?** → "No. All three were genuine findings during testing."
- **Q: What tools/versions?** → "JUnit 5, JaCoCo 0.8.12, Selenium WebDriver 4.27, Gradle, JDK 21, headless Chrome."
- **Q: What did you learn?** → "How to design test cases, apply black-box and white-box techniques, measure coverage, automate UI tests, and that testing finds real bugs."

**If asked something you don't know:** stay calm — "We focused our testing on the Health Profile and Authentication modules; that specific area wasn't part of our scope, but the same approach would apply."

---

## PART F — If something fails on the day (contingency)

- **No internet** → the **test suite runs fully offline** (this is what matters most). The app's *login* needs internet (Firebase), so **log in before the exam** and stay logged in; the Nutrition calculator then works offline. Never attempt live scanning.
- **Backend down** → expected and fine; only scanning/AI needs it. Everything you demo avoids it.
- **`gradle` command not found** → use the full path printed in `README.md`, or run `.\gradlew test` from the test folder.
- **First run is slow / downloading** → run the commands **once before the exam** so everything is cached; then they're fast.
- **Selenium can't find Chrome** → make sure Google Chrome is installed; Selenium downloads its own driver automatically.
- **They ask to see the app but scanning fails** → show the **Nutrition calculator** screen (offline) and the login screens instead.

---

## PART G — One-line glossary (quick revision)

- **Test case** — one input + the expected result.
- **Assertion** — the check inside a test (`assertEquals(1673.75, …)`).
- **JUnit** — the Java unit-testing framework.
- **JaCoCo** — the code-coverage tool.
- **Selenium** — the web UI automation tool.
- **Coverage** — % of code exercised by tests.
- **Defect / bug** — a flaw where actual ≠ expected.
- **BMR / TDEE** — calories your body burns at rest / in total per day (what the Nutrition module computes).

---

*Good luck — if you can explain Parts A, B and the 3 bugs, and run Demo 1, you've covered what matters most.*
