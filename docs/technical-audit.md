# AI-KAELP Technical Audit

## Phase 1 Findings

### Critical

- The live database contains 2,614 schools.
- 1,307 school records reference legacy LGEA identifiers that do not exist in `lgeas`.
- The application has legacy SQL references to a nonexistent `students` table; the authoritative table is `pupils`.
- No pupil records exist in the live database.
- The application must protect school-level and LGEA-level records at the route level.
- Several historical database and reset scripts exist and must not run automatically.

### High

- `app.py` contains 120 route definitions and should be split progressively into Flask Blueprints.
- The live database has 41 application tables, but several modules may still contain schema drift.
- Translation dependencies and model loading must be validated in a fresh environment.
- Production deployment configuration, CSRF protection, audit logging, and database backup procedures remain incomplete.
- Dashboard coverage differs across roles.

### Preserved

- No duplicate Flask route paths or duplicate Python endpoint names were detected.
- The current school-to-LGEA relationship uses `schools.lgea_id`, consistent with the handover document.
- The live database contains all 27 authoritative LGEA records.
- The special-character dataset and two model directories exist.
- 124 HTML templates and 14 static asset files were restored.

## UI Stabilisation

- A shared government-style navigation shell is implemented across authenticated pages.
- The login experience is now phone-first and uses a consistent green and gold institutional palette.
- Bootstrap, Bootstrap Icons, Andika and Source Sans 3 are self-hosted.
- The dashboard now provides role-specific attention areas and quick actions.
- Mobile sidebar navigation and print styles are included.

## Immediate Stabilisation

The database migration creates a timestamped backup, maps legacy LGEA identifiers `1-27`
to the authoritative identifiers `28-54`, and prepares the pupil compatibility fields used
by the existing user interface. Run it once and verify the foreign-key report afterwards.

## Remaining Acceptance Work

1. Complete route-level cross-school and cross-LGEA access tests.
2. Replace legacy pupil UI terminology and SQL with the authoritative `pupils` schema.
3. Complete pupil attendance and term report-sheet calculations.
4. Define and enforce the authoritative grading policy.
5. Validate both AI model directories and select the production translator.
6. Add CSRF protection and audit logging.
7. Split `app.py` into Blueprints without changing URLs.
8. Add role and database integration tests.
9. Document backup, restore, deployment, and operator procedures.
