# Living Task Queue

> Single source of truth for `arriendo-canchas` (`planning/v1`). History lives in Git and PRs.
> Zone legend (see `AGENTS.md` §4): `(red)` author-owned, `(green)` AI-allowed, `(blue)` AI review/edge-cases/defense.

## Plan: Arriendo Canchas v2.0 [epic:arriendo-canchas-v2] #P1

> Out of scope for v2.0: tournaments/walkover, weather widget, Bootstrap/jQuery migration, admin analytics panel, email password reset.

### Phase 0 — Hygiene and Baseline

- [ ] [AC-uap8] #P1 Remove shared-password credentials table from README and point to `03_dev_data.sql` (red) owner:human
- [ ] [AC-i5vx] #P2 Add Origin and Status section to README (academic v1, rewritten tested v2) (red) owner:human
- [ ] [AC-dula] #P2 Add local `just test` hook to `.pre-commit-config.yaml` after test harness exists (green) after:AC-hkle owner:agent exec:direct
- [ ] [AC-5qz5] #P2 Audit repository tree for dead files, unused imports, and stray scripts (blue) owner:agent exec:direct

### Phase 1 — Schema and Data Strategy

- [ ] [AC-wiw6] #P1 Write ADR-0001 deciding data access strategy (manual SQL, ORM, or unmanaged hybrid) (red) owner:human
- [ ] [AC-xqmd] #P1 Audit all 18 tables, constraints, and prose business rules against `docs/requerimientos.md` (red) owner:human
- [ ] [AC-hkle] #P1 Write ADR-0002 deciding test database strategy (`01_schema.sql` fixture vs migrations vs unmanaged models) (red) owner:human
- [ ] [AC-9yxg] #P1 Write ADR-0003 defining normalization, `DECIMAL` money, `UNIQUE` anti-overbooking, indexes, and `CHECK` constraints (red) owner:human
- [ ] [AC-gkxe] #P2 Apply approved ADR-0003 changes to `01_schema.sql`, `entidades_atributos.md`, and `diagram.dbml` in one commit (green) after:AC-9yxg owner:agent exec:direct
- [ ] [AC-t59r] #P2 Implement ADR-0002 test fixture and smoke test verifying DB connection and schema (green) after:AC-hkle owner:agent exec:direct
- [ ] [AC-57fy] #P2 Write 10 defense questions on the data model for live oral review (blue) after:AC-gkxe owner:agent exec:direct

### Phase 2 — Atomic Booking Core

- [ ] [AC-ndhg] #P1 Draft ADR-0004 skeleton documenting the current booking race condition (blue) owner:agent exec:direct
- [ ] [AC-6ko7] #P1 Define `UNIQUE (recurso, fecha, hora)` + transaction + `IntegrityError` handling and write failing test first (red) after:AC-t59r,AC-ndhg owner:human
- [ ] [AC-5wnd] #P2 Implement approved atomic booking template and error messaging (green) after:AC-6ko7 owner:agent exec:direct
- [ ] [AC-zzpe] #P1 Write real concurrency test with two competing connections (must fail on `v1.0-academica`) (red) after:AC-6ko7 owner:human
- [ ] [AC-scsb] #P2 Review price calculation (`Decimal`, positive duration, `hora_fin > hora`) (red) owner:human
- [ ] [AC-l9a7] #P2 Replace `except Exception: print(...)` with typed handling and actionable `logging` (red) owner:human
- [ ] [AC-8bio] #P2 Prepare defense questions on retries, mid-transaction MySQL failure, and `UNIQUE` vs `FOR UPDATE` (blue) after:AC-zzpe owner:agent exec:direct

### Phase 3 — Cancellations and Penalties

- [ ] [AC-3s20] #P2 Write test cases for cancellation windows (60m regular, 30m VIP), no-show, and progressive fines (red) after:AC-t59r owner:human
- [ ] [AC-jvxa] #P2 Implement cancellation and fine logic with `Decimal` and explicit transactions (green) after:AC-3s20 owner:agent exec:direct
- [ ] [AC-xzxv] #P2 Implement 5-fault block and 3-failed-login lock rules (red) after:AC-t59r owner:human
- [ ] [AC-lvid] #P2 Review edge cases (exact boundary cancellation, consumed booking, overlapping courts) (blue) after:AC-jvxa owner:agent exec:direct

### Phase 4 — Memberships and Money

- [ ] [AC-oi8m] #P2 Define and document CLP rounding rule (no decimals) (red) owner:human
- [ ] [AC-3txm] #P2 Write discount tests for 0%, 15%, 30%, and 100% boundary (red) after:AC-oi8m owner:human
- [ ] [AC-7wu2] #P2 Apply centralized currency formatting across views and templates (green) after:AC-3txm owner:agent exec:direct
- [ ] [AC-8lhf] #P2 Audit codebase for any `float` or `round()` usage (blue) owner:agent exec:direct

### Phase 5 — CI, Deploy, and Demo

- [ ] [AC-5cv3] #P2 Configure GitHub Actions with MySQL service, `just db-reset`, `just test`, and `djlint --check` (green) after:AC-t59r owner:agent exec:direct
- [ ] [AC-47oe] #P2 Deploy with Docker using environment variables and no repo credentials (green) after:AC-5cv3 owner:agent exec:orchestrate
- [ ] [AC-dpx6] #P2 Seed read-only demo user and document 5-step walkthrough (red) after:AC-47oe owner:human
- [ ] [AC-54tn] #P2 Add README demo section with live URL, demo credentials, and real screenshots (green) after:AC-dpx6 owner:agent exec:direct

### Phase 6 — Evidence and Case Study

- [ ] [AC-9kgu] #P2 Write `docs/caso-de-estudio.md` from template (red) after:AC-54tn owner:human
- [ ] [AC-7jji] #P2 Write README Process section covering v1, rewritten v2, and proven race bug (red) after:AC-zzpe owner:human
- [ ] [AC-sr0x] #P2 Add README Decisions table linking all ADRs (red) after:AC-9yxg,AC-ndhg owner:human
- [ ] [AC-mn4z] #P2 Capture real screenshots for README and portfolio (green) after:AC-47oe owner:agent exec:direct
- [ ] [AC-kql3] #P2 Audit README claims against actual code and tests (blue) after:AC-7jji owner:agent exec:direct

### Phase 7 — Defense and Release

- [ ] [AC-ilse] #P2 Generate 20-question defense bank ordered by difficulty (blue) after:AC-kql3 owner:agent exec:direct
- [ ] [AC-ukuw] #P1 Record oral defense passing all 20 questions without AI or notes (red) after:AC-ilse owner:human
- [ ] [AC-9uo1] #P1 Record live modification adding a business rule test-first (red) after:AC-ukuw owner:human
- [ ] [AC-d9ws] #P1 Tag `v2.0` and publish GitHub release to unblock `yordycg-portfolio` (red) after:AC-9uo1 owner:human

## Loose tasks

- [ ] [AC-av00] #P3 Review whether `ConnectionDB` should expose a uniform transactional context exec:direct #backlog
- [ ] [AC-gzac] #P3 Add measured test coverage metric to README exec:direct #backlog
- [ ] [AC-jsqi] #P3 Audit template accessibility (Lighthouse >= 90) exec:direct #backlog
