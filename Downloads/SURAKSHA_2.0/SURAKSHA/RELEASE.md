# SURAKSHA 2.0 release

## Official evidence register

| Programme | Availability | Last checked | Official sources |
|---|---|---|---|
| Pradhan Mantri Jeevan Jyoti Bima Yojana (PMJJBY) | active | 2026-12-01 | [Finance Ministry FAQ](https://financialservices.gov.in/pmjjby) · [Official consent and enrolment form](https://jansuraksha.gov.in/Files/PMJJBY/English/applicationform.pdf) · [Revised scheme rules](https://jansuraksha.gov.in/Files/PMJJBY/ENGLISH/Rules.pdf) |
| Pradhan Mantri Suraksha Bima Yojana (PMSBY) | active | 2026-12-01 | [Finance Ministry FAQ](https://financialservices.gov.in/pmsby) · [Official consent and enrolment form](https://www.jansuraksha.gov.in/Files/PMSBY/English/ApplicationForm.pdf) |
| Ayushman Bharat PM-JAY | active | 2026-12-01 | [Health Ministry scheme update](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2294278) · [NHA senior citizen FAQ](https://nha.gov.in/img/resources/English_FAQs_related_to_the_benefits_for_senior_citizens.pdf) · [Government funding and package benefits](https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=153181&lang=1&reg=3) · [Health Ministry coverage clarification](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2065611&lang=2&reg=48) · [NHA beneficiary portal](https://beneficiary.nha.gov.in/) |
| Pradhan Mantri Fasal Bima Yojana (PMFBY) | active | 2026-12-03 | [Official programme guidance](https://pmfby.gov.in/pdf/Revamped%20OGs_Final.pdf) · [Official programme guidance](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2237736) · [Official programme guidance](https://pmfby.gov.in/) · [Official application status](https://pmfby.gov.in/status) |
| Janani Shishu Suraksha Karyakram (JSSK) | active | 2026-12-03 | [Official programme guidance](https://nhm.gov.in/nhm/index4.php?lang=1&level=0&lid=171&linkid=150) |
| Ayushman Bharat–Arogya Karnataka (AB-ArK) | active | 2026-12-03 | [Official programme guidance](https://kla.kar.nic.in/council/Replies/unstarred/09122024/usq14%2809122024%29.pdf) · [Official programme guidance](https://www.india.gov.in/category/health-wellness/subcategory/health-resources/details/arogya-karnataka-scheme-karnataka) |
| Karunya Arogya Suraksha Padhathi (KASP) | active | 2026-12-03 | [Official programme guidance](https://sha.kerala.gov.in/?lang=en) · [Official programme guidance](https://health.kerala.gov.in/financialaiditemPDF/eyJpdiI6IlNYWjZZcENzYkNEWnFNeEh2SWphZFE9PSIsInZhbHVlIjoiMmFPdVZ0Y0Y1V0Z0dkxFR2FqQ2NSQT09IiwibWFjIjoiMTA5Y2MyODM5M2M1Njk2NDFmMWY5ZjY4NjA2MzQ3NDM4ZmNhY2E1MzkwNjVlN2I2MTk2Njg4ZjhlYmU0ZDI0YyIsInRhZyI6IiJ9) |
| Central Government Health Scheme (CGHS) | active | 2026-12-03 | [Official programme guidance](https://www.bis.gov.in/wp-content/uploads/2024/07/Guidelines-for-issue-of-CGHS-Card.pdf) · [Official programme guidance](https://vmmc-sjh.mohfw.gov.in/application-new-cghs-card-serving-employee) |
| Employees’ State Insurance (ESI) | active | 2026-12-03 | [Official programme guidance](https://esic.gov.in/attachments/citizens_charter/485c7209dc413fcd841d4f59191e05a4.pdf) · [Official programme guidance](https://esic.gov.in/attachments/publicationfile/Annual_Report_2024_2025_1768556111.pdf) |
| Rashtriya Swasthya Bima Yojana (RSBY) | discontinued | 2026-12-03 | [Official programme guidance](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1942082) |
| Arogya Bhagya for Karnataka Police | unverified | 2026-12-03 | [Official programme guidance](https://cag.gov.in/uploads/state_accounts_report/account-report-3-Appropriation-Account-2020-2021-061b878738742b0-16558377.pdf) |

PM-JAY includes the senior 70+ route. JSSK is a public health entitlement. A guidance link leads to official service instructions where a direct application transaction was not verified. Missing costs, age rules, exclusions and documents require provider confirmation.

## Files changed

Backend: app.py, catalog.py, engine.py, guide.py, import_catalog.py, strings.py.

Interface: templates/base.html, templates/screen.html, templates/portal.html, templates/directory.html, static/voice.js, static/style.css.

Data and deployment: data/reviewed.json, sql/schema.sql, .env.example, START_SURAKSHA.cmd, README.md and RELEASE.md.

Tests: tests/test_app.py, tests/test_postgres.py, tests/test_schema.py, tests/voice.test.cjs, tests/browser_flow.py.

## Verification

19 Python tests including PostgreSQL schema, reader, migration from the original three schemes and idempotent imports; 12 simulated speech tests; three mobile Chromium journeys through onboarding, results, filtered directory, comparison and assistant citations. Hosted Supabase, a live LLM call, real phone speech, Windows launcher execution and government enrolment transactions were not exercised. Model integration was tested with controlled valid and failing API responses.

## Database upgrade

Apply sql/schema.sql, then import data/reviewed.json using the published channel. Existing scheme versions and the original type question remain in the database. RLS is enabled on all four catalogue tables. The official_sources view exposes versioned source records under the invoking role. Requires PostgreSQL 15 or newer.
