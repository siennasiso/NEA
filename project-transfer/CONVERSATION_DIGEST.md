# Conversation and document-context digest (available-history summary)
**Compiled 23 December 2026. This file paraphrases accessible project conversation context and is NOT a verbatim archive of all chats.**

## Chronological themes
### June–August 2026: analysis, competitors, design and pseudocode
- Competitor research: Dogs Trust and others; user wanted pros/cons grounded in pet profiles, suitability detail, form usability, presentation and how feedback affects PawMatch. Requested aesthetically simple, pink interfaces and user-centred navigation.
- Design mockups: login, registration, admin dashboard, add animal, animal browsing/profile, questionnaire intro, individual questions, questionnaire results. Wanted Streamlit-feasible layouts (not elaborate app/application workflows outside scope). Research from client interviews, stakeholder surveys and competitor reports needs to be traceable to requirements.
- Registration pseudocode and validation: name presence/length/trim, email format/unique/lowercase, age integer 18+, password length/confirm/hash. Questionnaire: housing level, garden, time left alone, children, activity, species, etc.
- Analysis submitted in several revised PDF/DOCX versions; user wanted exact changes and evidence mapping. Latest confirmed analysis artifact visible in repository: `documentation/PawMatch_Analysis.pdf`.

### September–October 2026: repository, SQLite, design review, testing planning
- GitHub repository and Streamlit app setup; using SQLite; learning where to inspect DB and how pages connect.
- Design reviewed against OCR H446 top marks: concerns included inconsistent field names, matching safety rule (children suitability) and historical questionnaire responses vs updates in place. Requested flowchart fixes and design document revisions.
- Pre-development testing plan: test IDs mapped to analysis requirements and source labels; avoid bloated tables, include why each test is necessary, use planned inputs/expected results. Compared against exemplars. Post-development test plan later developed, intended to focus on cross-page integration and realistic user flows.
- Repo includes `documentation/PawMatch_Design.docx` (exact current contents should be read for authoritative requirement/test IDs).

### November 2026: development begins
- Started formal Development: auth database, animal schema, foreign keys, naming functions and code comments; registration/login; debugging records not showing in SQLite; admin roles (one admin credential was discussed).
- Requested short in-code comments plus Word arrow annotations, exact locations in the real files, clear tests and evidence. Admin dashboard style should be consistent with pink mockups and practical in Streamlit.
- A previously noted database-inspection helper issue was fixed in repository; real local DB state still needs separate verification.

### December 2026: deadline sprint and sections 4.1–4.6
- Two-week plan to finish Development by 3 Jan 2027 without Saturday work; user requested detailed daily goals, subsections and deliberate testing opportunities; original planner discussed in chats and may exist locally as a PDF but isn't included in this repository transfer.
- Sections 1–3 and 4.1–4.4 developed/documented; screenshots of working UI and DB Browser.
- 4.5: code reviewed for selecting filtered animals with an ID-labeled Streamlit selectbox, retrieving selected row and passing into shared edit form. Added comments to source; later decided to avoid documenting HTML-only heading code, emphasise Python `defaults = record or {...}`.
- 4.6: `validate_animal` + SQL `UPDATE ... WHERE animal_id = ?` + return/status/error handling. Added comments; test A3 performed using Luna breed Labrador -> Labrador cross. User only had one animal and explicitly removed the claim that other records were unchanged.
- User planned 24 Dec client review of success message at the top, asking it to be beneath Save Changes. Not verified as actual client feedback yet.
- User explicitly requested reminders DB1, DB2, DB3 still need doing.

## Key code-annotation and document preferences
- Exact file and current screenshot line range; code itself should have a few concise `#` comments FIRST when explicitly requested.
- 2–3 technical annotations per extract where possible, pointing to Python behavior, selection, dictionaries, SQL placeholders, validation and guard conditions.
- Intro paragraph + technical explanation + real UI evidence + actual test verdict.
- Mark screenshot descriptions accurately: if only Streamlit prevented entering age 50, that does not establish backend rejected it.
- Document Development in enough detail to meet assessment evidence, but avoid excessive pages, HTML dumps or long generic narratives.
- Original and revised Design field/test terminology must be reconciled carefully; do not silently rewrite all historical tests as completed.
- User may have uncommitted work on local checkout; avoid force-reset.
- All files and project handover notes should be regarded as potentially incomplete snapshots. Next assistant should use GitHub current state, latest user-uploaded documents and actual screenshots as primary source of truth.

## Transfer limitations and actions user still needs to take
1. Export original chat history from their ChatGPT account by user-controlled export methods if the receiving platform needs verbatim conversations. These tools did not provide an all-chats export.
2. Upload latest `Development.docx`, iteration screenshots, planner PDF, post-development testing exemplar and any locally stored revised analysis/design files as needed. They may exist only on the user's computer/chat attachments.
3. Ensure any local uncommitted VS Code modifications are committed/pushed using safe git procedures.
4. Confirm whether the receiver has permission to view this public GitHub repository, and avoid sending live credentials.
