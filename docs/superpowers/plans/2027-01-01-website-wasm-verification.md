# Blood Notes Website Wasm Verification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bring the existing blood-web/Wasm website implementation to a green, automatically scored final state without deploying it or changing the desktop app.

**Architecture:** The isolated `climb-website-wasm` worktree contains the existing Wasm island and static site builder. A small Python check runs the existing Blood checks and builds, then starts a temporary local HTTP server for the generated site and counts failed checks. Each climb step changes one implementation issue and must improve or preserve that score.

**Tech Stack:** Blood 0.0.30, blood-web commit `3d09b9d3a2099c84f9745422fa05c2d1a091cdfa`, Wasm32, Python standard library, Hill Climb.

**Spec:** `docs/superpowers/specs/2027-01-01-website-blood-web-design.de.md`

## Global Constraints

- Blood 0.0.30 and blood-web commit `3d09b9d3a2099c84f9745422fa05c2d1a091cdfa` remain pinned.
- Work only in the isolated worktree; leave the main checkout's uncommitted changes untouched.
- Do not change `website/public`, the desktop app, nginx, DNS, or deployment configuration.
- Generate the new site only under `website/target/dist`; keep `website/target` ignored.
- Preserve EN/DE content, both animations, and reduced-motion behavior.
- No commit, push, or deployment outside the climb branch authorized by the user.

## Review Focus

- Reduced motion must not start continuous animation or typing.
- Missing font/DOM measurements must not produce invalid canvas dimensions.
- Resize and scroll must refresh measurements without losing animation state.
- Demo typing must count Unicode characters and must not break Markdown.
- Both `/` and `/de/` must load the Wasm island and no old `blood.js`/`demo.js` scripts.
- A failed check must remain visible in the score; no test or guard may be weakened.

---

### Task 1: Locked automated score

**Files:**
- Create: `website/check.py`
- Create: `website/check_test.py`
- Test: `website/check.py` self-check through its normal execution

**Interfaces:**
- Consumes: the existing Blood workspace in `website/` and generated files in `website/target/dist`.
- Produces: final output line `failures=N`, where `N` is the number of failed checks; the theoretical floor is `0`.

- [ ] **Step 1: Write the check**

Use Python standard library only. Run, from `website/`, with the local Blood executable at `C:\Users\Chris\AppData\Local\Temp\blood-web-win\toolchain\blood-0.0.30\bin\blood.exe` and a test database under the ignored `target/` directory:

1. `blood --db <target-test-db> check --all-errors`
2. `blood --db <target-test-db> test --engine native`
3. `blood --db <absolute-target-test-db> build --release blood_notes_website.island.bw_call --target wasm32-unknown-unknown --emit cdylib -o <absolute-target-island.wasm>`
4. `blood --db <absolute-target-test-db> build --release blood_notes_website.site.main -o <absolute-target-site-build.exe>`
5. Run the absolute `target/site-build.exe` path from `website/` to regenerate `target/dist`.
6. Start a temporary loopback HTTP server for `target/dist` and request `/`, `/de/`, and the Wasm URL from `build-manifest.json`; require HTTP 200 and nonempty content.
7. Assert that both generated HTML pages contain `data-bw-island="blood_notes_website.island"` and do not contain `/blood.js` or `/demo.js`.

The executable can be overridden with the `BLOOD_BIN` environment variable for a negative self-test. With `--guard`, run only the Blood check and exit 0/1 without a score. In normal mode, print each command's exit code and a final `failures=N` line. Do not edit source files or tests from the check.

- [ ] **Step 2: Verify the check can fail and can pass**

Run `python website/check.py` from the repository root. Expected: it prints a numeric failure count and all individual exit codes. Run `BLOOD_BIN=C:\\nonexistent\\blood.exe python website/check.py`; expected: a failure count greater than zero. Run it again without the override and record the baseline.

- [ ] **Step 3: Commit the existing baseline and initialize Hill Climb**

On `climb-website-wasm`, commit only the copied Wasm sources, the approved spec, the existing website plan, and this verification plan as the baseline. Do not include unrelated files. Then run from the repository root: `python C:\Users\Chris\.dsh\skills\hill-climb\scripts\climb.py init website-wasm --goal "green blood-web/Wasm website build and browser smoke" --check "python website/check.py" --score "failures=(\d+)" --direction min --target 0 --after stop --guard "python website/check.py --guard" --lock website/check.py --lock website/check_test.py --lock website/island --lock website/site --lock website/workspace.blood --lock website/package.lock`.

Expected: baseline is measured, the check files are locked, and the climb branch is active.

### Task 2: Fix only measured remaining failures

**Files:**
- Modify only the implicated files under `website/island/` or `website/site/`.
- Test: existing `website/island/*_tests.blood` and `website/site/*_tests.blood`.

**Interfaces:**
- Consumes: `climb.py status`, `.hill-climb/website-wasm/last.txt`, and the existing Blood tests.
- Produces: one scored change per `climb.py try "<idea>"` step.

- [ ] **Step 1: Read the baseline and biggest blocker**

Run `python C:\Users\Chris\.dsh\skills\hill-climb\scripts\climb.py status website-wasm`. Expected: baseline score and the failing check are recorded; the largest blocker is identified before editing.

- [ ] **Step 2: Apply one minimal fix and score it**

For each step, make one change, then run `python C:\Users\Chris\.dsh\skills\hill-climb\scripts\climb.py try "<one-sentence idea and expected effect>"`. Expected: a win is kept or a loss is automatically undone; never edit the locked check to make it pass.

- [ ] **Step 3: Stop at the bar or plateau**

Continue only while `status` shows a useful gain. Expected: `BAR REACHED` at `failures=0`, or a documented blocker requiring user input.

### Task 3: Final verification and handoff

**Files:**
- Review only; no deployment files.

- [ ] **Step 1: Run the complete check and holdout/manual browser pass**

Run `python website/check.py` and the full Blood native test command. Expected: `failures=0`, all tests pass, and `/`, `/de/`, CSS, fonts, and Wasm return HTTP 200.

- [ ] **Step 2: Compare the real browser behavior**

Open the locally generated site and check both animations and reduced motion. Expected: no continuous animation or demo typing with reduced motion; any visual difference is reported explicitly rather than hidden by the score.

- [ ] **Step 3: Review the final diff and save the climb**

Review the whole branch diff, run `python C:\Users\Chris\.dsh\skills\hill-climb\scripts\climb.py save website-wasm`, and report the branch, score, checks, and unverified manual items. Expected: no changes to the main checkout or public deployment files.
