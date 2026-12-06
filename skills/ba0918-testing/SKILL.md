---
name: ba0918-testing
description: "How tests are written and run — test-first, what a test asserts, test doubles, deterministic and fast tests, which tests to run during and after a change, and mutation testing. Use when implementing a feature, fixing a bug, adding or reviewing tests, investigating a slow or flaky test suite, or running mutation testing, wiring it into CI, or investigating its survivors, timeouts or crashed runs. 日本語キーワード: テスト TDD テスト駆動 テストファースト レッドグリーン リファクタ 実装 バグ修正 モック スタブ テストダブル テスト品質 遅いテスト 不安定なテスト 決定論 待ち時間 変異テスト ミューテーションテスト mutation testing mutants 見逃し 生存 等価 時間切れ 差分実行 シャード メモリ枯渇 cgroup CPU 張り付き WSL クラッシュ CI タイムアウト"
metadata:
  ba0918-routing: required:implement
---

# Testing

## Scope

Applies to work that adds, changes or fixes behaviour in production code: how its tests are
written and how they are run. It includes running mutation testing and putting it in CI or a
hook. Test-first does not apply to natural-language artifacts (documentation, prompts, rule
documents) or to configuration with no behaviour of its own.

It does not cover the structure that makes code testable (the skill `ba0918-design`), how a test
is named (the skill `ba0918-placement`), when a result counts as evidence on accepting work or
what counts as excess verification (the skill `ba0918-verification`), or how a CI definition is
written (the skill `ba0918-ci`).

Terms used below:

- **Where people wait** — any place where neither a person nor an agent can move on until the
  result arrives: inside the implementation cycle, and pre-commit and pre-push hooks. A required
  check before merge and a scheduled run are not.
- **Real implementation** — the implementation the code under test actually uses.
- **Test double** — a stand-in with substituted behaviour for a real collaborator: a mock, a stub,
  a fake. Inputs of time and randomness are not test doubles: a fixed time, duration or seed
  passed as an argument, and an injected clock or generator whose values the test sets.
- **Local real implementation** — a real implementation that needs no network and no service
  started beforehand: a temporary directory, a repository created on the spot, an in-memory data
  structure.
- **Whole suite** — what the project's declared test command runs.

## Rules

### Write the test first

- Write no production code without a failing test. If code was written first, delete it and
  implement again from the test: a test written with that code still at hand describes the code
  instead of the behaviour, and passes without ever having failed.
- Run the test and read the failure before implementing. The failure must be caused by the
  behaviour being absent: a compile error naming a type or function that does not exist yet is
  valid; a typo, a load failure or an unrelated pre-existing failure is not. A test that passes
  at once observes behaviour that already exists — fix the test.
- Cover one behaviour per test. Implement only the least code that passes the current test.
- Refactor only while the tests pass, and add no behaviour while refactoring. When there is
  nothing to change, record what you examined and why it needs no change, then move on.

### Verify observable behaviour

- Assert on behaviour the caller or user can observe. Never assert that a test double exists or
  was called.
- Do not use test doubles. Build tests from pure functions and local real implementations.
- When logic cannot be checked without an external process or the network, fix the design, not
  the test: separate the logic from the boundary with the outside (the skill `ba0918-design`).
- Use a test double only at the boundary with an external that cannot run in the test
  environment, such as a third-party service. Report where you used one and why. Before replacing
  the real thing, list its side effects and keep every one the test relies on. Replace only the
  lowest layer, and give its responses every field the real one returns.
- Separating the logic does not leave the code that wires it in untested. Check changed
  behaviour with a test through the entry point its caller uses, asserting the observable
  result: through the real external where the test environment can run it — outside where
  people wait when that is slow — and otherwise with a test double at the lowest layer, under
  the condition above. Reporting changed code as untested does not satisfy this rule.
- Do not put a method that only tests call on a production class.

### Determinism

A test gives the same result for the same code however many times, in whatever order and
whenever it runs.

- Do not wait for real time to pass: no sleep, no timeout that actually elapses, no polling up
  to a limit.
- Do not read the current time.
- Do not assert on elapsed time ("finishes within N seconds").
- Inject times and durations. Check a specified value, such as the length of a timeout, as a
  constant.
- Do not use randomness whose failures cannot be reproduced. When random input drives a check,
  record the seed so the same failure can be reproduced, and keep each counterexample found as a
  fixed test.
- Do not depend on the order tests run in, on state shared between tests, or on the timing of
  concurrent work.
- For logic with a wide input space or nondeterministic elements, consider property-based
  testing, fuzzing or a formal proof.

### Speed

The shorter the tests take, the better.

- Every time tests run, record the time from the start of the command to its result. In the
  report, put the whole-suite time before and after the work side by side.
- Measure the time before the work by running the whole suite once when the work starts. A
  record on the same commit — a CI run, an earlier run in the same session — may be used instead.
- The default bar is "no slower". When the time after the work exceeds the time before, show
  with measurements what made it longer, shorten what can be shortened, and report why the rest
  is not.
- Also keep any limit the project declares. Only a project's declaration sets an absolute limit;
  this rule sets no number of seconds.
- Slow verification is of two kinds. A test slow for a reason that can be removed — an external
  process, waiting on real time — is not created among the tests this work writes or changes.
  Verification slow by nature — mutation testing, fuzzing, integration tests through the real
  external — is not made faster but moved out of where people wait: kept out of the whole suite
  and put in a required check before merge or a scheduled run.
- Keep the tests that go through a real external to what confirms the connection, one boundary
  at a time. Do not cover the cases of the logic through a real external.
- Do not fix existing tests that take a large share of the whole-suite time. Report which tests
  take how many seconds, with a proposal to make them faster or to move them out of where people
  wait, and continue with the requested work.

### What to run

- During the test-first cycle — confirming the failure, after implementing, after refactoring —
  run only the tests of the code you changed. Select them with the test runner's own filtering
  (path, module, name), and report what you filtered by.
- Run the whole suite before handing the work over (when the work is split into commits, before
  the last commit). If it fails, fix and run again. List pre-existing unrelated failures without
  fixing them.
- Use the test command the project declares. Without one, use the one conventional command of
  the language or framework. When neither settles it, choose the command the repository's CI or
  scripts run and state the choice. Do not invent a command the repository gives no basis for.
- Move through each stage of the cycle on the output of a run in a shell. Never say a stage is
  confirmed without having run it.

### Mutation testing

Mutation testing makes one small change to the code at a time — a mutant — and runs the tests to
see whether they notice.

- Run mutation testing inside a boundary that caps memory and CPU for its whole process tree.
  Never start it from an unbounded shell.
- When it shares a machine with other work, lower its CPU and I/O priority.
- Give each mutant a time limit derived from the time of the unmutated baseline run.
- Kill the processes a timed-out mutant leaves behind, before the next mutant or at the end of
  the run, and report how many were killed.
- On a virtualised development environment (WSL, a VM), also cap the whole environment from the
  host side.
- Apply the same boundary in CI as on a workstation.
- An agent does not wait for a mutation run to finish inside its implementation cycle.

Read `references/mutation-testing.md` — speed, scope tiers, where runs happen, the shape of the
gate, and its evidence — when you:

- introduce mutation testing to a project, or change its configuration or scripts;
- run it locally, put it in CI or a hook, or decide its scope or frequency;
- investigate survivors, timeouts or a failed run;
- add an equivalent mutant to the list, or review the list.

Read `references/resource-bounds.md` before running mutation testing on a machine or a runner for
the first time, and `references/cargo-mutants.md` before running or configuring cargo-mutants for
Rust.

## Judgment and exceptions

**A test double removes the path the logic runs on.** Replacing a slow collaborator with a double
removes the slowness and the logic's real path together; running every case through the real
external keeps the path and makes every case slow. Separating the logic from the boundary gives
both: the cases run as pure code, and one test per boundary proves the connection. That is why
the fix is in the design, and why the exception covers only an external the test environment
cannot run.

**Waiting is a defect of the tests.** Time is finite, and nothing moves while a person or an agent
waits; a faster implementation gains nothing when the tests take the time back. The bar is "no
slower" rather than a number of seconds because the right number depends on the project's size,
design and environment. A project that wants an absolute limit declares one.

**The whole suite runs before hand-over, not after each step of the cycle.** Running it after
every step multiplies its time by the number of steps, and as tests accumulate the waiting
returns. Filtered runs during the cycle and a whole run before hand-over catch the same breakage.
The baseline taken when the work starts is another whole run, unless a record on the same commit
exists.

**Slow existing tests are reported, not rewritten on the way.** Rewriting them unasked puts an
unrequested change ahead of the requested one, and when it is large the requested work never
starts.

**The mutation boundary is in this text because the run may be unintended.** An agent can start
mutation testing meaning only to run the tests. A mutant can allocate without end, spin a loop,
or start a server that outlives its test, and an unbounded run can pin the CPU and freeze the
host. A limit inside a virtual environment protects that environment; only a limit set from the
host protects the host.

## Examples

When a test double is allowed:

```
Bad:  the call to an external process is slow, so its caller is replaced with a mock; no test
      runs the branch that decides what to do with the result
Good: the decision is a pure function tested case by case; one test runs the real process to
      confirm the connection
Good: a third-party payment API cannot run in the test environment; the lowest layer of its
      client is replaced with a fake returning every field the real response has, and the report
      names the fake and why
Bad:  the decision is moved into a pure function and tested; the entry function rewritten to
      call it has no test, and the report says it needs the external — the entry function could
      still behave as before and no test would fail
```

Filtered runs and the whole run:

```
Bad:  the whole suite after implementing and again after refactoring, in every cycle
Bad:  only the passing tests are run, and the report does not say how they were selected
Good: during the cycle, the runner's name filter selects the changed module's tests, and the
      report says so; the whole suite runs before hand-over, its time beside the time before
      the work
```

Randomness that can and cannot be reproduced:

```
Bad:  random input from an unrecorded seed; a failure seen once cannot be reproduced
Bad:  "use no randomness" — which rules out property-based testing
Good: a property-based test that prints its seed on failure; the counterexample it found is
      kept as a fixed test
```

## Evidence

Show these outputs rather than asserting the tests are sound.

- **Failure first**: the output of the new test failing, with the kind of failure and its message
  quoted.
- **During the cycle**: the output of each filtered run, and what it was filtered by.
- **Refactor**: the output of the run after it — or, when nothing was changed, what was examined
  and why it needed no change.
- **Before hand-over**: the output of the whole-suite run and its duration, with zero failures
  caused by the change and pre-existing failures listed, beside the duration before the work.
- **When it got slower**: the measurements showing what made it longer, and either the
  shortening or the reason for not shortening it.
- **Order**: a diff or history showing the test file before, or in the same commit as, the
  implementation it drove.
- **When a test double was used**: where it is and why.
