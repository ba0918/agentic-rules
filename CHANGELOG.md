# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

A change that alters the meaning of a rule — as opposed to rewording, reformatting or adding
examples — is a breaking change and is listed under `Changed` with a **BREAKING** marker.

## [Unreleased]

## [0.23.0] - 2026-12-07

### Changed

- The plugin description in `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`
  now names "reuse before build", so it covers `ba0918-reuse` along with the other seventeen
  skills, and `plugin.json` adds `reuse` and `placement` to its keywords.
- `ba0918-secrets` has a shorter description that names its subjects instead of restating its
  conditions. The rules in its body are unchanged, and its trigger situations and Japanese
  keywords are kept.

### Fixed

- `ba0918-scaffold` no longer contradicts itself about skills without routing metadata. Its
  "Table agrees with reality" evidence now compares the generated table against the enumerated
  skills that declare a valid `ba0918-routing` value, instead of requiring every enumerated skill
  to appear in the table.
- `ba0918-scaffold` now enumerates the shared cross-tool skill directories `~/.agents/skills/`
  and `.agents/skills/` as well, and records each skill by its bare `name` rather than a
  runtime's plugin-prefixed display form.

## [0.22.0] - 2026-12-07

### Changed

- **BREAKING** `ba0918-tdd` and `ba0918-mutation-testing` are removed. Their rules now live in
  `ba0918-testing`, which is rewritten as the single testing rule and declares
  `ba0918-routing: required:implement`, so it is read on every implementation instead of only
  when its description fires. Mutation testing has no routing row of its own any more: the
  resource boundary and "do not wait on a run" are in the body of `ba0918-testing`, and the rest
  of the mutation-testing rules are in its `references/mutation-testing.md`, together with
  `references/resource-bounds.md` and `references/cargo-mutants.md`, which keep their content.
  The old quick reference, red-flag list, and the evidence items for breaking the behaviour on
  purpose, for searching mock assertions, for matching mock fields and for searching non-test
  callers of each added method are gone. To migrate: regenerate the `AGENTS.md` routing table
  with `ba0918-scaffold` (the `implement` row becomes `ba0918-testing` and the `mutation` row
  disappears); replace `ba0918-tdd` and `ba0918-mutation-testing` with `ba0918-testing` wherever
  your own instruction files or delegation prompts name them; and where skills were installed
  one by one, remove the two old skill directories and update `ba0918-testing`.
- **BREAKING** The whole suite no longer runs at every step of the test-first cycle, as
  `ba0918-tdd` required. Under `ba0918-testing`, while confirming the failure, after
  implementing and after refactoring, only the tests of the changed code run, selected with the
  test runner's own filtering, and the report says what they were filtered by. The whole suite
  runs before the work is handed over; the baseline taken when the work starts, to measure the
  time before it, is another whole run unless a record on the same commit exists.
- **BREAKING** `ba0918-testing` narrows when a test double may be used. `ba0918-tdd` allowed one
  wherever a real collaborator was impractical; now tests use no test doubles, logic that needs
  an external process or the network to be checked is separated from that boundary instead, and
  a test double is allowed only at the boundary with an external that cannot run in the test
  environment, with where and why reported. Inputs of time and randomness are not test doubles:
  a fixed time, duration or seed passed as an argument, and an injected clock or generator whose
  values the test sets. Separating the logic does not leave the code that wires it in untested:
  changed behaviour is checked through the entry point its caller uses, by its observable result.
- **BREAKING** `ba0918-design`'s evidence for "no logic in glue code" no longer asks for an
  orchestrator test "asserting delegation only", which is met most naturally by replacing the
  delegate and asserting it was called — what `ba0918-testing` now forbids. It asks for a test
  through the orchestrator asserting its observable result, beside the domain test.
- **BREAKING** `ba0918-testing` adds rules for determinism and speed. Tests do not wait on real
  time, read the current time or assert elapsed time; times and durations are injected;
  randomness must be reproducible from a recorded seed; tests do not depend on order, shared
  state or concurrent timing. Every test run's duration is recorded, the report puts the
  whole-suite time before and after the work side by side, and by default the work must not make
  the suite slower; when it does, the measurements and the reason are required. Verification that
  is slow by nature is moved out of the whole suite to a required check before merge or a
  scheduled run. The duration record is now part of the completion evidence.

## [0.21.0] - 2026-11-28

### Changed

- **BREAKING** `ba0918-testing`'s quick reference no longer answers "tests written after the
  code" with "write the test first next time". It now says to delete the code and implement
  again from a failing test, which is what `ba0918-tdd` already required; the two rules
  contradicted each other, and an agent reading only `ba0918-testing` kept code that
  `ba0918-tdd` says to discard.
- The descriptions of `ba0918-reuse`, `ba0918-release` and `ba0918-verification` no longer
  restate rule procedures (the search ladder's rungs, the conditions for creating a tag, how
  review verdicts are aggregated). They name the subject instead. The rules in the bodies are
  unchanged; only the text an agent reads when deciding whether to load the skill is shorter.
- **BREAKING** `ba0918-documents` names `.agents/tmp/` as the place for session-local working
  notes, where it named `.agents/scratch/`. A project that ignores only `.agents/scratch/` has to
  ignore `.agents/tmp/` instead and keep its working notes there; a project that ignores all of
  `.agents/` needs no change.
- **BREAKING** `ba0918-tdd` no longer says to ask when neither the project's declarations nor
  the ecosystem's convention settles the test command. The agent now chooses the command the
  repository's CI or scripts run and states the choice, and still does not invent a command the
  repository gives no basis for. An unattended run no longer stops at this point.
- **BREAKING** `ba0918-delegation` relaxes two executor-table rules. An executor is written as
  the most specific identifier its interface accepts, and where the interface accepts only an
  alias, the alias is written with the date it was bound; an alias was previously forbidden
  outright. A row may also be updated on an explicit user decision, recorded in Evidence as
  unmeasured until a measurement replaces it; previously only a measured failure or improvement
  justified an update. A table that satisfied the old rules still satisfies the new ones.
- `ba0918-scaffold` moves what it states about Claude Code's loading of `AGENTS.md` — the
  version where native support starts, which files suppress it, the Project instructions
  setting — from `SKILL.md` to `references/claude-code-loading.md`, with the date they were last
  checked against Claude Code's documentation. The scaffold's behaviour is unchanged.

## [0.20.0] - 2026-10-20

### Changed

- **BREAKING** `ba0918-diff-review` asks for more than the reason behind each group: explain what
  the group does — the behaviour, mechanism, or model it introduces — well enough that the reviewer
  can judge it without reading every line, with diagrams for structure and flow, pseudocode for
  logic, concrete before-and-after examples, and coined terms defined. Scale the explanation to the
  consequence rather than the diff size, giving specifications and plans the fullest one. Before
  handing it over, check the explanation against the bytes: a reader who has not seen the work
  restates the change from the explanation alone, then compares it with the diff. A presentation
  that carries only reasons, judgment points, and a pointer to the diff no longer satisfies the
  rule.

## [0.19.0] - 2026-10-04

### Changed

- **BREAKING** `ba0918-scaffold` no longer generates the `CLAUDE.md` shim (`@AGENTS.md`). Its
  reachability report now checks `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md` from the
  working directory through all ancestors, accounting for effective imports and the Project
  instructions setting. It reports when the router and its routed rules cannot load, without
  creating, changing or deleting Claude instruction files. For older Claude Code or sessions
  without native `AGENTS.md` support, users must manually create a `CLAUDE.md` beside
  `AGENTS.md` containing `@AGENTS.md`, including on new setups. Existing working shims can stay;
  remove one manually only after confirming every session can load the router without it.

## [0.18.0] - 2026-10-04

### Added

- `ba0918-rust` — a rule for Rust code and its build configuration, routed to Rust work
  (`required:rust`): choose the edition, toolchain and crate versions from the official source
  or the registry rather than from memory; declare the edition, MSRV and lints once at the
  workspace and inherit them, check the MSRV in CI and pin the toolchain; gate on the formatter's
  check, the linter with warnings as errors over all targets, and the whole workspace's tests,
  with lints chosen one at a time and never by group; suppress with a reasoned `expect`; typed
  library errors instead of `String`, no unwrap outside tests and `expect` only with the reason
  it cannot fail; no wildcard arm on the crate's own enums; unsafe forbidden where not needed and
  every unsafe block commented; borrow before cloning; no output or exit from library code;
  current standard-library idioms checked against the MSRV; the lockfile committed; no `todo!()`
  or `dbg!()` left in finished work. The manifest, toolchain and gate form is in
  `references/project-setup.md`, the rule-to-lint map in `references/lints.md`, and the
  older-to-current idiom table in `references/modern-idioms.md`.

## [0.17.0] - 2026-10-04

### Added

- `ba0918-mutation-testing` — a rule for running mutation testing, routed to mutation-testing work
  (`required:mutation`): run inside a boundary that caps memory and CPU for the whole process tree,
  at lower priority on a shared machine, with a per-mutant time limit, leftover processes reaped,
  an outer cap on WSL or a VM, and the same boundary in CI; get speed by making the suite fast
  first, then per-mutant test selection after comparison, then shards, and same-machine
  concurrency only when measured faster; gate merges on the diff from the merge base, run the whole
  code base on a schedule as issues, and gate releases on the diff from the previous release; never
  run it in commit or push hooks and never make an agent wait on it inside its implementation loop;
  gate on zero survivors after reasoned, refutation-checked equivalent declarations, with no skip
  annotations or exclusion settings, unfinished runs treated as failures and the tool version
  pinned. Linux, container, WSL and CI resource limits are in `references/resource-bounds.md`, and
  the cargo-mutants form in `references/cargo-mutants.md`.

## [0.16.0] - 2026-10-04

### Changed

- **BREAKING** `ba0918-verification` and `contracts/oracle-evidence.md` tighten the third evidence
  condition, "the specification states the rule": the rule must be in the specification for a
  reason other than giving an oracle something to enforce. Adding CI configuration or release
  procedures to the specification solely to justify a test does not satisfy this condition.
  Workflow skills carrying a copy will update it in their next release.

## [0.15.0] - 2026-10-03

### Added

- `ba0918-ci` — a rule for CI/CD pipeline definitions, routed to CI work (`required:ci`): follow
  the repository's existing pipelines and fix their breaches rather than copy them; refer to every
  external action, reusable workflow, image or downloaded tool by an immutable reference with the
  version as a comment, keep pins current with an update tool, and treat an adopted lockfile as the
  source of truth; declare token permissions with read-only as the default, use OIDC, and pass a
  secret only to the step that uses it; never run untrusted contributors' code with secrets or
  write access, never paste event data into script text, and restore no cache in release jobs; a
  time limit on every job, superseded runs cancelled, and shell steps that stop on failure; logic
  in repository scripts and stable names for required checks. The GitHub Actions form of each rule,
  a starting skeleton, and the actionlint and zizmor evidence are in `references/github-actions.md`.

## [0.14.0] - 2026-10-03

### Added

- GitHub Releases with automatically generated release notes when a version tag is pushed.
- `ba0918-documents` — a rule for a repository's hand-written documents, routed to document work
  (`required:document`): one tree of kinds under `docs/` (entry point, `spec/`, `architecture/`,
  `decision/adr/`, `decision/records/`, `plans/`, `guides/`, `notes/`) with session notes in
  `.agents/scratch/` (only that subdirectory ignored), a location declared by the project or a document tool taking precedence; no new
  directory on an agent's own judgment; a search before creating, one current document per kind and purpose (a later
  decision or discussion is recorded as a new record) and no
  content copied from another document or a machine-readable source; a lifetime per kind
  (current, record, expiring) with stale documents corrected or deleted in the change that makes
  them false, overturned records marked, no archive directories, and records never read as
  current fact; a minimal format without status or history notes in current documents; and
  `docs/README.md` as the entry point.

### Changed

- **BREAKING** `ba0918-placement` points to `ba0918-documents` for document files, and adds two rules that
  apply in every session: a change that makes a document false corrects or deletes it in the same
  change, and decision or discussion records are not read as evidence of current behaviour.

## [0.13.0] - 2026-09-30

### Added

- `ba0918-worktree` — a rule for version-control worktrees, whoever creates them, routed to
  worktree work (`required:worktree`): every worktree of a repository in one directory,
  `.agents/worktrees/` unless the project declares another, excluded from version control and
  from tools that ignore the ignore file; one worktree per branch and task, its directory named
  after the branch and never left with a tool-generated name, based on an explicitly chosen
  branch; one writer per working tree with no written resource shared between worktrees; work
  pushed before a task is reported done, worktrees removed through version control once their
  branch is merged or abandoned, no force removal of unpushed work or deletion of an unmerged
  branch without approval, and the worktree list kept as a ledger of live tasks.
- `README-ja.md`, a Japanese translation of the README, linked from the top of both files. The
  English README remains the authoritative text.

### Changed

- The README is reorganised: a route comparison table leads the install section, per-agent
  instructions keep only what a user needs, and the skill list is grouped by the kind of work
  each skill governs.

### Fixed

- The validator's test fixtures no longer appear as installable skills. `gh skill` finds
  `SKILL.md` outside `skills/` too, and offered the two fixture skills, `ba0918-alpha` and
  `ba0918-beta`, alongside the real ones; their documents are now stored under another name and
  restored only in the copy the tests build.

## [0.12.0] - 2026-09-28

### Added

- `ba0918-gui-structure` — a rule for the structure of GUI screens, independent of any framework
  and routed to GUI work (`required:gui`): a screen built from one top-level component and one
  component per region, each drawing itself; one owner for every piece of state, with saved and
  cross-region state owned by the application state and held in the UI by the top-level component
  alone, and region-local state kept in its component; read-only view data flowing down and user
  actions flowing up as events that only the top-level component mediates, with keyboard input
  left to the framework's own child-to-parent propagation; at most one open dialog, held as one
  state with its priority written in one place; redraw by component; drawing that never writes
  state; focus moves between regions decided by the top-level component; machine-checkable rules
  enforced by types, visibility and quality gates, the rest checked in review; and components
  tested from view data alone alongside integration tests through the top-level component. How the
  rules are realised in a given framework is left to each project's own documentation.

## [0.11.0] - 2026-09-24

### Added

- `ba0918-skill-authoring` — a rule for writing agent skills, loaded from its description when a
  skill is written, revised, split or merged rather than from the routing table: one domain per
  skill with its scope and neighbours stated first; size treated as a cost paid on every read,
  with situational content moved to `references/` while safety reflexes stay in `SKILL.md`; no
  dependence on a single tool, model or runtime, and other skills referred to by name only;
  extension by addition, with meaning changes declared; descriptions that carry the triggers
  rather than the rules; and wording chosen by the kind of rule, with importance conveyed by
  reasons rather than emphasis. For procedural skills it requires the conditions for running
  side effects in both the body and the description, and running them only on an explicit
  request.

## [0.10.0] - 2026-09-23

### Added

- `ba0918-delegation` — a delegation prompt names each rule whose contract it inlined, so the
  delegate treats those as already in force instead of reading them again; a rule left unnamed
  is still read by the delegate. Pairs with the read-once wording of the generated `AGENTS.md`.

### Changed

- **BREAKING** `ba0918-scaffold` — the generated `AGENTS.md` now states how often a routed rule
  is read: once per context, again only after the context is compacted or cleared or the rule
  itself changes, and not at all by a delegate whose prompt names that rule as already inlined.
  Agents following a regenerated `AGENTS.md` stop re-reading the same rules before every piece of
  work. Regenerate `AGENTS.md` to pick it up; an existing one keeps the old wording until then.
- `ba0918-tdd` — test command detection now names where a project declares its command
  (its `PROJECT.md`, a manifest's test script, or a build target) before falling back to the
  ecosystem's conventional command, instead of listing marker files and their default commands.

## [0.9.0] - 2026-09-13

### Added

- `ba0918-secrets` — the environment a session runs in as a class of confidential context, framed
  as an extension of the existing audience test rather than a second principle: the account a
  session runs as, the absolute path of its working clone, its home directory, the machine's
  hostname, the identity version control is configured with, and the session identifiers its
  tooling appends all locate a place and a person the way an internal hostname does. The audience
  comparison now applies to what a session writes itself and not only to what it carries in,
  because a path read off the machine has no source document to compare against; the rule surface
  now covers the fields a session fills in on the way out — the author and committer identity, and
  any trailer a tool appends — and not only the artifacts it writes. A location is named relative
  to the repository root, environment-specific facts stay in session-local working state or in
  delegation text rather than in a committed document, and the identity and trailers a commit
  carries are judged by the same audience test as its content — an address naming a person
  crosses, one the owner already publishes does not, and a trailer crosses when it points that
  audience at work it was never shown. The path form of this class has a fixed shape where the
  other kinds of confidential context do not, so the evidence it owes is mechanical: a list-free
  search of the staged diff and the commit message for absolute-path prefixes, and a `git log`
  reading of the outgoing range's identity and trailers. Because metadata is fixed when a commit
  is made rather than when it is pushed, that check is stated to belong before the commit. The
  search's blind spot is stated too: a bare list of names — the directories beside a working clone,
  the other clones on a machine — discloses the same existence with no shape to search for, so the
  output of a command whose scope was wider than the repository is not committed at all; only the
  part concerning the repository is reproduced, with its source named. The provenance evidence item
  now covers that output alongside passages written from a private document. The destinations the
  rule counts now include the calls a session makes outward — a search query, the arguments of an
  external or MCP tool — and the text handed to a delegate is a sink only once its audience has
  been checked, since a delegate running on another provider is a wider one. The scope statement
  says what the rule does not decide: whether a body of material may be processed by a third-party
  service at all, which is a policy question settled before the session rather than at each paste.

### Changed

- **BREAKING** — `ba0918-secrets`: the list of private identifiers that outgoing text is searched
  against may no longer live in the repository's local-only exclude file. That file is not cloned,
  so the next machine, the next fresh checkout and CI each start without the control and nothing
  reports its absence. The place now has to satisfy both conditions at once — never staged, and
  still present after a fresh clone — which leaves a location outside the repository, or a path
  inside it that the repository's own distributed ignore file excludes.
  `references/leak-response.md` states both, and states that a control the next environment
  starts without is not a control.

## [0.8.0] - 2026-09-03

### Added

- `ba0918-verification` — the four conditions under which an oracle (a test, a check, or a
  fixture) counts as evidence: the condition it produces has a named operational producer in a
  supported environment, its subject is the product or a check rather than the oracle itself,
  the rule it enforces is stated by the specification, and every wording, file layout, or
  internal name it pins is declared there as a contract. Framed as an extension of "a claim is
  not evidence", never as a second principle: an observation made under an unreachable
  condition is not evidence either. A finding that demands a new oracle is complete only when
  it shows the oracle meets those conditions; one that does not becomes a recorded proposal or
  a documented disagreement, never a fix. A requirement whose only oracle would fail them is
  recorded as UNVERIFIED, per requirement, with the reason and a proposed disposition. Judged
  by the conditions, never by size; evidence is scoped to the diff under review.
- `contracts/oracle-evidence.md` — the same conditions in a copyable form for the workflow steps
  that write requirements or plans and do not read the skill. A copy carries the rule name and
  the agentic-rules release version it was taken from, so a copy left behind by a change to the
  source is found by comparing versions.

## [0.7.0] - 2026-09-01

### Added

- `ba0918-design` — a seam gate, framed as a facet of testability rather than a second
  principle: an interface, injection point, registry, or configuration switch is introduced only
  when the same change contains a test that needs it or a second implementation behind it;
  otherwise the concrete thing is called directly. Judged by counting users in the diff, never
  by predicted need; evidence is scoped to the seams the change at hand introduces. The existing
  rule against abstractions justified only by a future replacement stays as its special case.
- `ba0918-diff-review` — a rule for presenting a set of changes to a person for review: grouping
  them by the intent behind each change instead of by file, carrying the reason and the points
  that need judgment with each group, keeping the rendering faithful to the bytes, and naming the
  reviewed paths and content identities as the approval target rather than a summary. It also
  requires a review surface the reviewer can keep and open with their own tools, so that hosting
  it anywhere stays optional and consented to.

## [0.6.0] - 2026-08-23

### Added

- `ba0918-readability` — a rule for translating technical results into human-readable output
  without deleting claims, conditions, uncertainty, or traceable evidence. It also keeps decision
  context near choices and puts long results in a suitable reading surface instead of duplicating
  them into narrow conversations.

### Changed

- The marketplace manifest no longer lists the skills, and `scripts/validate.py` no longer
  checks such a list against `skills/`. A plugin's skills load from the `skills/` directory
  under its source by default, so the list repeated a scan the runtime already performs while
  charging every skill added an edit to a file that decided nothing. What loads, and from
  which paths, is unchanged.

- **BREAKING** — `ba0918-release`: the unreleased changelog section is a delta against the
  latest release, never against the previous commit. A later change to something still
  unreleased amends or removes the pending entry rather than adding another one, a defect no
  release ever shipped gets no fixed entry, and before the first release the section describes
  what that release delivers rather than the history of building it. A project that has been
  logging every unreleased change as its own entry folds those entries together on upgrade.

## [0.5.0] - 2026-08-16

### Added

- `ba0918-secrets` — confidential context and third-party material as a second protected class
  alongside credentials: internal project and product names, internal hostnames, customer
  names and confidential document content are kept out of any destination whose audience is
  wider than the source's — a public repository's code, documentation, commit logs, issues and
  pull request text, and a broader private one alike. The test is the destination's audience,
  not the value's shape; for unlicensed copyrighted works the licence decides instead, in any
  destination, a private one included. The leak-response section gains an information-leak
  variant where containment replaces revocation, taken per exposed surface — history rewritten
  across every affected commit, ref names, discussion titles, bodies and comments with their
  edit histories — each surface re-checked after the cleanup, since cleaning one never clears
  another. That rewrite carries the same explicit approval gate as the credential path. Leaked
  material with no stable identifier (a paraphrased document, copied code) is located from its
  provenance rather than by search, through inventory, prevention and re-check alike. Evidence
  gains four checks that make the new class verifiable rather than asserted: outgoing text
  against a list of private identifiers held outside the working tree, a named source and
  audience comparison for document-derived passages (a paraphrase carries no name for a search
  to find), the licence and its attribution for each copy of third-party material, and a
  post-containment accounting that separates the surfaces the response reached from the ones
  beyond it — fetched clones, forks, caches — recorded as unresolved rather than claimed as a
  purge.

### Changed

- `ba0918-secrets` moves its two leak-response procedures and the evidence they owe into
  `references/leak-response.md`, read when a leak is suspected or confirmed. No rule changed
  meaning and nothing left the distribution unit — the skill directory is what ships — so the
  relocation is compatible under the criterion above. `SKILL.md` keeps the part that must not
  wait: suspicion alone is enough to report and to stop what is still moving, and the explicit
  approval gate covers revoking a credential, rewriting shared history and deleting discussion
  revisions. It names the file to read next.
- `ba0918-secrets` states each norm once. The approval gate and the report-first rule each
  stood in five places across rules, judgment and two procedures; `Rules` now covers prevention
  only and a single `After a leak` section covers response. Three bullets keeping a credential
  out of commit messages, out of logs and out of prompts became one bullet naming every
  destination — with an explicit exclusion for presenting the value to the service it
  authenticates against, since the general-principle wording would otherwise widen the ban
  beyond the scope of the previous specific list. `Judgment` took back the rationale that had
  drifted into the evidence checklist, and two sentences that had become hard to parse were
  rewritten.
- The design spec gains a division of labour between `SKILL.md` and `references/`. The 500-line
  cap is a limit, not a budget: what a skill is read for in every session stays in `SKILL.md`,
  what only a specific situation needs moves to `references/`, safety reflexes stay behind
  whatever else moves, and a norm written in three or more places inside one skill is
  consolidated — the accepted duplication between skills is a rule about distribution units,
  not a licence to repeat a norm within one.

## [0.4.0] - 2026-08-16

### Added

- `ba0918-design` — a replaceability lens, framed as a facet of testability rather than a
  second principle: keep representations specific to a dependency or a storage mechanism
  inside their declared boundary; when changing a persisted format, test the chosen change
  path (compatible read, migration, or explicit rejection); never add an abstraction whose
  only justification is a future replacement. Judged by declared contracts and tested change
  paths, never by stated intent; evidence is scoped to the changed public surface of the
  diff at hand.
- `ba0918-reuse` — a conditional addition to the adoption record: when a newly adopted
  dependency fixes a persisted format or a public contract, the record states what it fixes.
  No unconditional boilerplate line; fixation by self-built parts stays with the boundary
  rules of `ba0918-design`.

## [0.3.0] - 2026-08-15

### Added

- `ba0918-reuse` — reuse-before-build discipline: decomposition of a task into
  independently decidable layers before any implementation approach is chosen, an
  eight-rung search ladder per layer — from questioning whether the layer is needed at
  all, through the codebase, the standard library, the platform, installed dependencies
  and not-yet-installed ecosystem staples, through a few lines written in place, down to
  minimal self-implementation — an adopt-or-build record with a one-line reason for
  every layer with no exemption for human-suggested technology, judgment of the record
  rather than the verdict, a project-set time limit on the search, and escalation to a
  human before any forced large self-implementation.

## [0.2.0] - 2026-08-14

### Added

- `ba0918-delegation` — delegation discipline: an orchestrator that delegates work instead of
  performing it, five fixed role contracts (orchestrator / implementer / investigator /
  reviewer / bulk-executor), self-contained delegation prompts, a take-home contract for
  results, and an executor table that binds roles to executors in the user's own environment —
  no model, vendor or price bindings inside the skill itself.
- `ba0918-verification` — verification discipline: observable evidence instead of completion
  claims, worst-of aggregation of review verdicts with a missing required reviewer recorded as
  UNVERIFIED, findings treated as data rather than authority, hand-off hygiene toward external
  systems (scoped diff only, credential scan, sealing delimiters), and narrow escalation
  conditions.
- `ba0918-scaffold` now generates a `CLAUDE.md` shim — a single `@AGENTS.md` line — when none
  exists, so the generated router is actually read by Claude Code. An existing equivalent
  reference is left untouched (idempotent), and any other existing `CLAUDE.md` gets a diff
  presented instead of an overwrite, the same gate as `AGENTS.md`.
- `ba0918-release` — release discipline: one canonical version location per project, a bump
  whenever a release carries a user-visible change, a change of meaning recorded as breaking, a
  tag issued for every release — created only after the project's checks pass, and issued with
  the version heading and the comparison link as one operation — and published tags never moved
  or reused: a published release is fixed by releasing a new version.
- APM ([microsoft/apm](https://github.com/microsoft/apm)) as an install route, documented in
  the README — APM resolves the `.claude-plugin/plugin.json` this repository already carries
  as a plugin collection and discovers `skills/` on its own, so no repository-side change was
  needed.
- Codex CLI as an install route — `.claude-plugin/plugin.json` declares the plugin's identity,
  and Codex installs from the marketplace manifest this repository already carried.
- OpenCode as an install route — `package.json` and `.opencode/plugins/agentic-rules.js`
  register `skills/` as a skill path. Nothing is injected into a session; the rules that apply
  at all times are delivered by the `AGENTS.md` that `ba0918-scaffold` generates.
- A version-sync check in `scripts/validate.py`. `plugins[0].version` in
  `.claude-plugin/marketplace.json` is the canonical version, and `.claude-plugin/plugin.json`,
  `package.json` and the newest release heading of this file are checked against it.

### Changed

- **BREAKING** — `ba0918-secrets`: revoking a leaked credential is now executed by a human, or
  by the agent only under explicit approval — the same gate as rewriting shared history.
  Reporting the leak becomes the first, blocking task, and external operations involving the
  affected credential stop while approval is pending. "Revoke first, clean history second"
  keeps its priority; only the actor changed.
- **BREAKING** — `ba0918-scaffold` runs only when the user explicitly requests the scaffolding
  work itself, never as a side effect of another task. Being loaded as a candidate from its
  description is not permission to write files; the description now states the same condition.
- The design spec's shared-source migration trigger became a staged clause: duplication between
  skills is accepted (self-containment outranks deduplication), a validator sync check is added
  only if drift between copies causes real harm, and a shared source is reconsidered only if
  that fails. A new spec section requires file-writing procedural skills to run only on an
  explicit request.
- The version in `.claude-plugin/marketplace.json` moved from `metadata.version` to
  `plugins[0].version`, so the file names the version once. Declaring it there also decides how
  updates reach the plugin routes: an installed copy follows this version instead of the latest
  commit, so a user-visible change ships only once the version is bumped.

## [0.1.0] - 2026-08-13

### Added

- `ba0918-design` — design principles with testability as the supreme goal.
- `ba0918-placement` — the four quadrants of information placement.
- `ba0918-tdd` — the test-first contract.
- `ba0918-testing` — testing anti-patterns.
- `ba0918-commit` — commit splitting and message conventions.
- `ba0918-secrets` — credential detection, staging ban, exposure prevention, incident response.
- `ba0918-scaffold` — generation of `AGENTS.md` and `PROJECT.md` from installed rule skills.
- `scripts/validate.py` — validator for this repository's conventions, standard library only.
- `.claude-plugin/marketplace.json` — distribution metadata for the Claude Code plugin route.
- CI running the validator, the validator's tests, and `npx skills-ref validate`.

[Unreleased]: https://github.com/ba0918/agentic-rules/compare/v0.23.0...HEAD
[0.23.0]: https://github.com/ba0918/agentic-rules/compare/v0.22.0...v0.23.0
[0.22.0]: https://github.com/ba0918/agentic-rules/compare/v0.21.0...v0.22.0
[0.21.0]: https://github.com/ba0918/agentic-rules/compare/v0.20.0...v0.21.0
[0.20.0]: https://github.com/ba0918/agentic-rules/compare/v0.19.0...v0.20.0
[0.19.0]: https://github.com/ba0918/agentic-rules/compare/v0.18.0...v0.19.0
[0.18.0]: https://github.com/ba0918/agentic-rules/compare/v0.17.0...v0.18.0
[0.17.0]: https://github.com/ba0918/agentic-rules/compare/v0.16.0...v0.17.0
[0.16.0]: https://github.com/ba0918/agentic-rules/compare/v0.15.0...v0.16.0
[0.15.0]: https://github.com/ba0918/agentic-rules/compare/v0.14.0...v0.15.0
[0.14.0]: https://github.com/ba0918/agentic-rules/compare/v0.12.0...v0.14.0
[0.13.0]: https://github.com/ba0918/agentic-rules/compare/v0.12.0...c6018a7bd7aa7c59c96798d60f705cd9f893ad6f
[0.12.0]: https://github.com/ba0918/agentic-rules/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/ba0918/agentic-rules/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/ba0918/agentic-rules/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/ba0918/agentic-rules/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/ba0918/agentic-rules/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/ba0918/agentic-rules/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/ba0918/agentic-rules/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/ba0918/agentic-rules/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/ba0918/agentic-rules/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/ba0918/agentic-rules/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ba0918/agentic-rules/releases/tag/v0.2.0
