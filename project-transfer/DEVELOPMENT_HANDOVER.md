# Development handover — exact stages and code pointers
**As of 23 December 2026.** These are historical pointers, not guaranteed stable line numbers; recheck the main branch.

## Implementation overview
- `app/app.py`: app entry point/auth and navigation.
- `app/pawmatch_auth.py`: user database, registration/auth, Argon2id password hashing, administrative authentication.
- `app/pawmatch_animals.py`: animal schema, field validation, create/update/delete/fetch.
- `app/pages/7_Admin_Dashboard.py`: role restriction, animal management and edit forms; code contains many HTML strings for interface styling, but key development evidence is Python.
- `app/pawmatch_matching.py`: matching algorithms/score to document later.
- `app/view_database.py`: local database inspection helper. Previously fixed an issue where viewing the users table inadvertently triggered migration code; this fix does not prove all migrations are correct.
- `app/requirements.txt`, `app/README.md`, `app/DATABASE_GUIDE.md`: setup guidance.
- `app/tests/`: test code; inspect independently for coverage.

## Sections already covered
### Section 1–2: setup/database design
SQLite, users/animal tables and database relationship explanations. Earlier user asked about foreign keys and database setup, and how to inspect SQLite. A past issue: account creation appeared successful but no record was visible where expected; confirm exact DB file, connection and query in any future debugging. DB1–DB3 remain outstanding.

### Section 3: registration and login
Validation: name 2–50 characters, email check/uniqueness/case and whitespace normalization, 18+ age requirement, password minimum length and matching confirmation, password hashing with Argon2id. Do not imply passwords are stored plaintext. Admin credentials/role checking; only intended admin credentials should access admin section. Client feedback documented. R4 and R6 (admin access) handled.

### 4.1 Administrator dashboard and access control
Admin-only view; adopter attempting administrator URL went to **login**, not necessarily homepage. The recorded observed behavior takes precedence over assumptions.

### 4.2 Add animal form
Shared `render_animal_form(mode, record)` for add and edit; details include animal characteristics and suitability factors, description, photo. Many HTML snippets simply style the display; prioritise Python annotations.

### 4.3 Animal validation
`validate_animal(values)` in `pawmatch_animals.py`; blank name, too-short description (<20 characters), upper age boundary 50 interaction tested. Differentiate Streamlit widget limit from the backend's validation. Do not describe invalid records as stored without DB evidence.

### 4.4 Create and save
`create_animal` INSERT into SQLite with parameter placeholders; `cursor.lastrowid` returns new ID. Valid saved animal **Luna**, Dog, Labrador, age 2. DB Browser/table and admin count showed 1 record. A1 valid-add success test PASS was recorded.

### 4.5 Select and load edit record
In `app/pages/7_Admin_Dashboard.py` near lines **542–584**:
- `fetch_animals(search, species_filter)`: filtered retrieval.
- `ids = [int(r["animal_id"]) for r in records]`.
- `lookup = {int(r["animal_id"]): r for r in records}`.
- stateful selection `selected_index`, `st.selectbox("Select a record to edit", ...)`, showing "#ID — Name (Species)".
- `fetch_animal(int(selected_id))`, then `render_animal_form("edit", selected)`.
- `defaults = record or {...}` near lines 147–155 uses saved record for edit; dynamic HTML headings around 173–189 are stylistic and need not be emphasized.
GitHub comments were inserted for these mechanisms.

### 4.6 Validate/save edits
In `app/pages/7_Admin_Dashboard.py` near lines **334–367**: `validate_animal(values)`; if invalid then `st.session_state[error_key] = validation_errors` and `st.rerun()`; otherwise in edit mode `update_animal(int(animal_id), cleaned)`; success flash and rerun.
In `app/pawmatch_animals.py` near lines **373–397**: SQL `UPDATE animals SET ... updated_at = CURRENT_TIMESTAMP WHERE animal_id = ?` and parameter binding `(*_database_values(animal), animal_id)`. Check `cursor.rowcount == 0` and handle SQLite errors.
A3 test recorded: select Luna, change breed Labrador -> Labrador cross, save; screenshot shows updated record and success message. Do not assert unseen save/reopen checks. No second animal was available.
Code comments added in both files for validation, SQL and update.

## Next sections: 4.7 and 4.8
**4.7 Confirm and delete:** Use the delete tab in admin dashboard and `delete_animal(animal_id)` in `pawmatch_animals.py` (SQL DELETE scoped by primary key). Record TWO separate observations: cancel leaves row present; confirm removes disposable row. Save DB evidence and check empty/missing record. Be careful if using Luna as only test animal; consider backup / a disposable record and user consent before deleting real data.
**4.8 Test/review CRUD:** Review create, retrieve, update, delete (and validation), record any integration defects, compare to Design tests. DB1–DB3 outstanding.

## Later development schedule from original 2-week planner
- 24 Dec: Section 5 home/browse/animal profile + client review (proposed save-success placement change).
- 27 Dec: Section 6 questionnaire.
- 28–29 Dec: Section 7 weighted matching algorithm and hard suitability constraints.
- 30 Dec: Section 8 My Matches / My Account.
- 31 Dec: Section 9 integration.
- 1 Jan: technical/design alignment.
- 3 Jan: finish, final evidence/backup.
- User does not work Saturday. Schedule may need updating based on real progress.

## Important algorithm/design discussions still to resolve
- Proposed matching score: **72 maximum points**, threshold **70%**. Earlier design allowed a pet unsuitable for children to pass overall weighted score even if that factor scored zero; this is a safety flaw. Incorporate compulsory exclusions (e.g., children compatibility) when appropriate; verify against the final Design and actual code before documenting.
- Housing level, garden access, hours alone, family children presence, exercise and species preferences represented in questionnaire and animal data.
- Design has evolved: animal activity represented as `Low`, `Moderate`, `High` in current UI rather than old numerical codes; some original fields such as "Available" status may not be present in current schema.
- User had concerns about design/pseudocode/flowchart consistency and plans refinement; do not promise all discrepancies fixed.

## Evidence style
Use section intro, 2–3 clearly cropped Python screenshot segments, annotations that explain *why* data structures or checks are used, screenshot of real running interface/database, test plan, expected and observed results (PASS only if verified), short technical justification. Avoid excessive prose or fabricated FAILs.
