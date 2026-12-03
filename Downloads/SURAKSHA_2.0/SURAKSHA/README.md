# SURAKSHA

A mobile-first, account-free insurance finder for India, with an initial Karnataka focus. Choose ಕನ್ನಡ, हिन्दी or English. SURAKSHA 2.0 includes 11 catalogue records across central, Karnataka and Kerala programmes. Nine are active, one is historical and one has unverified current terms. See RELEASE.md for source links and review dates.

## Run on Windows

Install Python 3.12. Extract the ZIP. Double-click START_SURAKSHA.cmd inside the extracted project to launch on port 5055. For manual setup, Open PowerShell **inside the folder containing this README**. These commands work without activating a virtual environment.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe run.py
```

Open **http://127.0.0.1:5000/** in your browser. Stop with Ctrl+C. If port 5000 is in use, run the last command with `--port 5001` and open port 5001. Reuse your existing .env when upgrading.

## Run on macOS or Linux

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
python run.py
```

The bundled catalogue works with only Python and the installed dependencies. Node is optional for development tests. Flask renders full HTML pages. All core tap and type journeys also work with JavaScript disabled.

## A two-minute demonstration

1. Open the app. It attempts a spoken welcome; the three visible language buttons and replay control are always available. Browsers that block automatic speech require a tap on replay.
2. Choose Kannada, English or Hindi. Answer the required name, age and monthly insurance budget separately. Type or tap the microphone. Edit the transcript directly in the answer field and click Continue. Use Back to edit a previous answer. The microphone never starts on its own.
3. With age 35, choose accident insurance and answer the participating-account question. Enter no account numbers. Inspect PMSBY's annual premium, benefits, limits, source and official enrolment form.
4. Save the result, compare it with another option, or switch languages. Start over clears the discovery session.

## Updating an existing installation

Stop Flask. Copy the updated application files into your existing project, preserving your private .env, virtual environment and instance directory. Install requirements if needed. Local mode loads data/reviewed.json; a legacy local CATALOG_MODE=demo also loads the reviewed file. In Supabase mode rerun sql/schema.sql and then import the published file below before restarting. Existing demo rows can remain in PostgreSQL; the application reads only the published channel. Bookmarks for retired fictional records disappear from the active list. Existing completed profiles can continue or edit their details.

## Project structure

```text
SURAKSHA/
  app.py                  Flask routes, journey state and validation
  run.py                  Local development server
  sessions.py             Expiring server-side sessions in a separate SQLite file
  engine.py               Three-valued rule evaluation and question selection
  catalog.py              Evidence checks and catalogue readers
  import_catalog.py       Transactional version import and review history
  strings.py              English, Kannada and Hindi interface copy
  data/reviewed.json      Reviewed scheme catalogue and localized question definitions
  sql/schema.sql          Private PostgreSQL schema for Supabase
  templates/base.html     Shared navigation, privacy controls and page structure
  templates/screen.html   Screen templates and scheme-detail macros
  static/style.css        Responsive layout, focus styles and reduced motion
  static/voice.js         Opt-in recognition, confirmation and replay
  tests/                  Flask, engine, speech and PostgreSQL tests
  .env.example            Placeholder configuration
  requirements.txt        Python dependencies
```

## Supabase setup

1. Create or open a Supabase PostgreSQL project. Run the contents of **sql/schema.sql** in the project's SQL Editor. The private `suraksha` schema contains the catalogue only. Do not add it to the exposed Data API schemas.
2. Open the project's **Connect** panel. Copy a PostgreSQL direct or session-pooler connection string, using the session pooler if your network needs IPv4. Substitute your database password and URL-encode reserved characters. Keep it in the backend's **.env**. The access token or project API URL cannot be used as a PostgreSQL DSN.
3. For initial setup, use a database role allowed to insert into the catalogue tables. Set the following values, using the actual DSN from your project.

```dotenv
CATALOG_MODE=supabase
CATALOG_CHANNEL=published
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST:5432/postgres
DB_SSLMODE=require
```

4. Import the reviewed catalogue using the active Python environment.

```bash
python import_catalog.py data/reviewed.json --channel published --reviewer "Project maintainer"
python run.py
```

On Windows without activation, replace `python` with `.\.venv\Scripts\python.exe`. Repeat the import to verify idempotence. A successful import exits with code 0. Restart Flask after changing .env. With this configuration, every catalogue screen reads PostgreSQL. Connection, schema or validation failures yield a localized error page and HTTP 503.

5. In SQL Editor, inspect the new rows.

```sql
SELECT scheme_id, version, channel FROM suraksha.versions WHERE channel='published' ORDER BY scheme_id;
SELECT scheme_id, reviewer, reviewed FROM suraksha.reviews WHERE channel='published' ORDER BY scheme_id;
```

On a fresh database expect 11 published versions and 11 reviews after importing the supplied file. For deployment, give a separate existing runtime role only the read privileges it needs. Replace `suraksha_reader` with that role's name, configure its credentials in the web server environment, and keep the writer DSN with the importer.

```sql
GRANT USAGE ON SCHEMA suraksha TO suraksha_reader;
GRANT SELECT ON suraksha.questions, suraksha.versions TO suraksha_reader;
```

Use HTTPS, a production WSGI server targeting `app:app`, and `SECURE_COOKIE=1` for a hosted deployment. Configure certificate verification with your provider's CA for production. The bundled run.py is for local development. The current session store is intended for one application host on a private disk. Multiple independent hosts need a shared session backend.

Supabase connection reference: https://supabase.com/docs/guides/database/connecting-to-postgres

## Assistant configuration
The local assistant searches localized reviewed facts, handles follow-ups using the previous scheme IDs, and cites official sources. Set OPENAI_API_KEY and optionally OPENAI_MODEL in the server environment to enable model-assisted evidence selection. A configured provider receives the question and a shortlist of public scheme descriptions. The model can return only record IDs and section keys; displayed facts come from the catalogue. Without credentials or on a timeout the same question uses local retrieval. Never enter personal identifiers in the assistant. Feedback buttons store aggregate helpfulness counts locally.

## Supabase upgrade
Before rerunning the schema, create the dedicated reader role if you use one. The migration adds crop insurance and enables row-level security. The schema creates read policies for an existing suraksha_reader. Grant schema and table read privileges as described above. Keep imports under an authorised writer/owner. Rerunning the migration after creating the role installs its policies. Existing scheme versions and review history are retained.

## Adding a verified scheme

Use data/reviewed.json as the format reference. Give additions a new scheme ID or create a new version for corrections.

1. Check the administering agency's current scheme page, rules and official application instructions. Record the specific source URL, document section and supporting passage for each substantive claim. Review the effective version, exceptions, location requirements, age boundaries and payment frequency. A host allowlist only checks a URL's structure. Human reviewers must check its authority, currency and meaning.
2. Give the record a stable ID, an increasing integer version and a protection kind of life, accident, crop or health. Set status to published and reviewed to the actual review date. Translate the name, descriptive text, questions, choices, condition labels, steps, source titles and document requirements into all three languages.
3. Add source objects with unique IDs, localized titles, HTTPS URLs and evidence passages. Reuse an evidence ID for several facts only when its passage supports each one. Include the official application or application-instructions URL among the sources. Government and NIC subdomains are accepted. If an agency uses a different official domain, independently verify it before adding the exact hostname to OFFICIAL_HOSTS.
4. Each overview, rule leaf, rule group, document, application step and supplied premium references a source ID in its **evidence** field. Keep payment amounts in integer paise. For a fixed premium, use `{"paise": INTEGER, "frequency": "annual" or "monthly", "evidence": "SOURCE_ID"}` as the data shape. Use JSON null for an unverified rate. The UI shows an average monthly comparison for a known budget and retains the actual payment frequency. If the charge varies or needs a payment model outside these two frequencies, leave the premium unset until that model is implemented.
5. Build rules from inclusive age ranges and question-option equality leaves. Nest **all** and **any** groups. A base rule with an exception is an **any** group containing the ordinary route and the complete exception route. Keep requirements shared by both outside that group under **all**. The evidence for a group must substantiate the relationship. If the supported operators cannot express a rule faithfully, extend the evaluator and its tests before publishing.
6. Add only questions that change or clarify these rules. Questions and options use stable canonical keys, including unknown. Keep existing question order and wording immutable in a channel. Append a new key for a changed question. Classify each document as mandatory or conditional and include its triggering condition in its localized text. Check that any empty document list genuinely represents no required items. Order steps by application sequence.
7. Have a reviewer check the source passages, translations, required information, costs and all alternative paths. Use a new version number for corrections. The importer validates before writing, records the reviewer, rejects changed existing versions and imports the batch in a transaction.
8. Import the reviewed file and then restart with `CATALOG_MODE=supabase` and `CATALOG_CHANNEL=published`.

```bash
python import_catalog.py data/reviewed.json --channel published --reviewer "Reviewer name"
```

The bundled file contains 11 records. The published channel serves the highest imported version per scheme. The tables store nested rules, evidence passages, documents, steps and translations inside versioned JSONB snapshots. Questions and options are independent of scheme snapshots. Review history has a foreign key to the exact reviewed version. Limit database write access to the importer operator so direct database edits cannot bypass this workflow.

## How matching and privacy work

- **Supported, contradicted and unknown** are evaluated on each leaf. Any contradicted required child rules out an all-group. Any supported alternative satisfies an any-group. A group remains unknown when unanswered conditions could change its outcome.
- The next question comes only from unresolved branches of viable schemes. An explicit unknown is retained and is never repeatedly requested. Changed answers rebuild the path and prune obsolete responses. Results show supported conditions and unresolved checks. Budget affects affordability information only.
- The catalogue and transient answers live separately. An HTTP-only cookie carries a random identifier. The server stores its hash alongside the answers and a CSRF token. A session expires after 30 minutes of inactivity. Start over deletes its row immediately. Expired rows are removed on subsequent requests. On an idle server, run `python -m flask --app app purge-sessions` periodically for physical cleanup. Restrict the instance directory to the service account and omit it from backups. Saved results are session bookmarks.
- There are no trackers, account requirements, external fonts, uploaded documents or audio recording endpoints. Browsers may use their speech provider when the user taps Speak. Reviewed answers are staged temporarily in the session. Continue saves each step and completes the profile on the budget step. Free-form text outside the displayed choices produces a validation message.

## Tests

From the project folder with the virtual environment active:

```bash
python -m unittest discover -s tests -v
node --test tests/voice.test.cjs
```

Node 20+ is sufficient for the second command. Normal Python discovery runs 17 tests and skips the two optional PostgreSQL tests. The 12 JavaScript tests separately exercise kn-IN, hi-IN and en-IN with controlled browser speech engines.

On a supported **Linux Python 3.12** development machine, install the optional disposable PostgreSQL test dependency. Run as an ordinary user with socket creation available.

```bash
python -m pip install pgserver==0.1.4
TEST_SCHEMA=1 TEST_POSTGRES=1 python -m unittest discover -s tests -v
```

TEST_SCHEMA exercises the real schema, inserts fixtures and reads them through a standalone PostgreSQL backend without network sockets. TEST_POSTGRES starts a disposable local database and exercises the psycopg importer, repeat import, immutable versions, reader and Flask details screen.

### Browser tests

With the virtual environment active:

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_flow.py
```

To use an installed Chromium executable, set CHROMIUM_PATH to its absolute path. The test starts an isolated Flask server and a 360px-wide browser. It exercises the greeting, localized spoken prompts, manual microphone activation, editable recognition, numeric confirmation, text input, unknown budget and results using controlled speech engines.

### Verification and remaining checks

- 17 Flask/rule tests and both real local PostgreSQL tests passed (schema and live psycopg import/read). Hosted Supabase requires your project connection string.
- Three mobile-width Chromium journeys passed, one for each language, from the welcome prompt through explicit confirmation to a government scheme result.
- 12 speech logic cases exercise the three locales. The browser tests use simulated audio providers; real-device pronunciation, microphone recognition and autoplay permissions depend on the device.
- Official scheme facts and destinations were checked against ministry, Jan Suraksha and NHA publications. Portal login, enrolment, personal eligibility, branch KYC requirements, and individual hospital packages were not verified for a specific person. The portal URL is identified by NHA; its interactive service was inaccessible during the review.
- Fixed country is India. The catalogue describes the national PM-JAY benefit; Karnataka-specific additions and state-specific hospital packages have not been independently verified.

### Physical-device voice and accessibility checks

For **each language separately**, open localhost or an HTTPS deployment. Use the finder without granting microphone access. Tap Speak, permit access, say a displayed option and check the editable transcript. Edit an incorrect word before confirming. Repeat on onboarding with a number and verify its value before continuing. Speak a number as digits or edit number words into digits. Replay a question and an assistant answer. Deny permission and confirm that tapping and typing still work. A browser may have recognition without a matching synthesis voice, or vice versa. Verify actual pronunciation, recognition accuracy and device support on the intended phones.

Use Tab, Shift+Tab, Enter and Space through the journey. Check focus outlines, skip link, form labels and the live status region. Enable reduced motion and verify that the finder still navigates immediately. Test narrow phone widths, text enlargement and horizontal scrolling inside the comparison table. Native screen-reader and physical-phone usability have not been independently certified.

The no-match route links to the official national scheme discovery portal: https://www.myscheme.gov.in/
