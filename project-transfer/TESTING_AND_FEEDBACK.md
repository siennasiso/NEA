# Testing, client feedback, outstanding items
**Date:** 23 December 2026

## Tests from recent work
| ID | Purpose | Actual evidence / next action |
|----|---------|-------------------------------|
| A1 | Add-animal validation and valid record creation | Validation was explored with blank name, short description, and out-of-range age. Valid Luna (Dog, Labrador, age 2) saved; DB Browser showed an animal row and admin dashboard one total record. Separate validation and successful submission evidence. |
| A3 | Edit animal | In 4.6, change Luna breed `Labrador` -> `Labrador cross`, save, view updated record. Screenshot showed updated breed and confirmation. Verify reopened persistence if not yet independently done; do not claim any other animal unchanged because only one animal exists. |
| Delete-animal (use exact ID from final Design) | Cancel/confirm delete | **Not completed as of handover.** Cancel should leave the row; confirm should delete it; use disposable data. |
| DB1 | Database test | **Outstanding** — do not mark PASS; consult Design for its exact input/expected result. |
| DB2 | Database test | **Outstanding** — do not mark PASS; consult Design for its exact input/expected result. |
| DB3 | Database test | **Outstanding** — do not mark PASS; consult Design for its exact input/expected result. |

## A3 table wording, adjusted to what actually happened
- **Objective:** Check editing an existing animal updates its saved details without creating a duplicate.
- **Planned input:** Select Luna, change breed Labrador to Labrador cross, save, reopen and inspect the updated record.
- **Expected:** Luna's breed is Labrador cross; same animal ID; no duplicate.
- **Actual evidence observed:** Screenshot of updated Luna row and a success confirmation. The full leave-and-reopen action was not separately proven in available chat evidence; check before writing it as tested.
- **Do not use:** “All other animals remain unchanged,” unless a second animal is created and actually compared.

## Original Design testing vs observed Development tests
Original animal example “Nova” with numerical exercise and housing values was replaced by actual Luna data. The original test matrix also contained numerous boundary values that were *planned* but not all demonstrated. Do not rewrite a historical planned test as if every input was executed. In the Design, if modifying for current implementation, distinguish “original design plan” and “revised test input due to implemented interface”.

### Tests discussed
- Names: original plan lengths 1, 2, 50, 51.
- Ages: original plan -1, 0, 0.5, 2.5, 40, 41.
- Exercise: old numeric codes vs actual Low/Moderate/High.
- Hours alone: original plan -1, 0, 24, 25.
- Short description: <20 characters.
- For robust CRUD: invalid edit leaves DB unchanged; valid edit persists; cancel delete leaves record; confirm delete removes it.

## Client review planned (NOT YET confirmed)
User plans a client review on **24 December 2026** and wants to raise the placement of the update confirmation message:
- Current behavior: green success banner appears at the TOP of the administrator dashboard after Save Changes.
- Requested refinement: show confirmation directly BELOW the Save Changes button so it is visible at the point of action.
- Record client quote/feedback only after it actually happens. Then document proposed response, implement and capture before/after UI, retest.
- This is relevant for iterative design refinement, evidence of stakeholder involvement, and evaluation.

## Other reminders and risk controls
- DB1–DB3 definitely still outstanding.
- Post-development testing should be more end-to-end/integration-focused than iterative tests and map to success criteria. A previous exemplar of Post Development Testing was reviewed in project chats.
- Preserve genuine results; an intentionally induced failure must be a real observed failure, not a fabricated one.
- Do not delete Luna prematurely if needed for test comparisons. Use a test database/backup.
- GitHub is public: do not include actual account passwords, personal interview data, unredacted screenshots, or exported private chats.
