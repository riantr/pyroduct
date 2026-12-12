# AGENTS.md

Guidance for AI coding agents working in **riantr/pyroduct** — a pure-MoonBit module that
turns two Chinese philosophy texts into runnable, tested state machines (subject / group /
society / multi-agent), plus an evolution layer, a research-agent coordinator, a
from-scratch DoubleML, and a cross-check against the published `riantr/moonbit_doubleML`.

Long-form context lives in `README.mbt.md` (English) and `README.zh.mbt.md`
(Chinese); read it before non-trivial changes.

## Commands

```console
moon test                              # all tests (default target: wasm); currently
                                       # 253/253 on wasm + 2 snnref on native
                                       # + 4 ifacescan on native
moon test --target native snnref       # spike-sediment experiment (native only)
moon test --target native tools/ifacescan  # .mbti drift tripwire (native only)
moon run --target native cmd/ifacescan # scan every tracked .mbti (reads the disk)
python tools/gen_iface_data.py         # refresh audit/iface_data.mbt from the real
                                       # .mbti files — run it after `moon info`
moon check                             # type/warn check
moon info                              # regenerates every pkg.generated.mbti (tracked)
moon fmt                               # format; `moon fmt --check` must stay clean
moon run cmd/main -- report            # CLI: report (default) | multi | group | society |
                                       # evolution | cycle | coordinator | dmlref | causal |
                                       # audit | fleet | mutants | mbti | mermaid | dot |
                                       # genesis |
                                       # course |
                                       # naming | slots | loop | principle | intuition |
                                       # ml | ml-export | all | society-mermaid |
                                       # group-mermaid | nested-mermaid | journey |
                                       # viz | spec | association | pathsum |
                                       # algebra | petri | aho | buchi
                                       # (`intuition` = 直觉读法：备忘录读成背景直觉的仓库）
                                       # (`causal` = 0.163.3 深用：敏感性／多重检验／异质性）
                                       # (`audit` = 三鉴自审计（结构鉴／类型鉴／行为鉴）：主体机当程序读）
                                       # (`fleet` = 同一套三鉴扩到群体机与社会机：两台机无槽无终点）
                                       # (`mutants` = 迁移表变异网：三台机×六族破坏 18 处逐处被抓）
                                       # (`slots` = 驱动槽归位表, `loop` = 位置 × 槽的执行契约)
                                       # (`nested-mermaid` = 嵌套视图：11 阶段为复合状态容器)
                                       # (`journey` = 行程视图：一次行走的局部图 + 样式标注)
                                       # (`spec` = 规格导出：主体机即 JSON 数据，词汇表防漂移)
                                       # (`association` = 未定的软关联（JPDA 面镜像）：β 权重/熵/argmax 一致性)
                                       # (`pathsum` = 泛半环路径和：tropical 最短路 + 性质谓词，参照 FiniteStateTransducers.jl)
                                       # (`algebra` = 机器代数（Ragel 面）：算子映射/主线分解/最小商——三对孪生)
                                       # (`petri` = Petri 网面（CarlAdam 镜像）：库所/变迁/标识/发火/守恒，多托肯并发)
                                       # (`aho` = 回忆结构（Aho-Corasick 面）：触发句前缀树/失败链/输出合并)
                                       # (`buchi` = ω-视角（Büchi 面）：非空性/活性潜势/停滞词——结构不强迫活性)
moon run examples/plr                  # also: examples/irm, examples/cross_check,
                                       # examples/consumer,
                                       # moon run --target native examples/sediment
moon run --target native cmd/coord     # coordinator CLI with real disk I/O; writes
                                       # .openseek/coordinator-state.txt (gitignored)
python tools/apply_fmt.py              # copy `moon fmt --check`'s canonical copies back
                                       # (byte-for-byte: `moon fmt` cannot rewrite files
                                       # in this sandbox, and a binary copy cannot mangle
                                       # encoding the way Get-Content/Set-Content does).
                                       # The file list is DISCOVERED, not hard-coded —
                                       # a hard-coded list went stale and then the tool
                                       # said "nothing to do" while `moon fmt --check`
                                       # was still red.
python tools/mutate_review.py          # review harness: mutation table for all
                                       # Loops plus the predicate census (the count
                                       # is computed from the table — never
                                       # transcribe it into prose here). Each entry reverts one
                                       # construct to its old/wrong shape, re-runs
                                       # `moon test`, and the criteria MUST go red.
                                       # `python tools/mutate_review.py loop6` runs one
                                       # group. Exit 0 only if every mutation turned a
                                       # criterion red — so it can gate CI rather than
                                       # depend on someone reading the output. Verdicts
                                       # are also written to tools/mutation_review_log.md
                                       # (committed) so the claim is auditable without
                                       # re-running a working-tree-mutating pass.
                                       # A compile error is NOT a catch (reported as
                                       # COMPILE-ERROR) — a mutation rejected by the
                                       # compiler proves the syntax, not the criteria.
                                       # Surviving mutations must be classified as
                                       # equivalent or a named gap.
                                       # Groups: loop1..loop6, props (the predicate
                                       # census), audit (the gate audit), deontic
                                       # (the rule base), contract (DbC), replay
                                       # (deterministic replay), axis (the other
                                       # axis of the same table). The harness also
                                       # snapshots and restores the generated
                                       # `pkg.generated.mbti` after every mutation —
                                       # `moon test` rewrites them in place, and a
                                       # stale interface makes the NEXT mutation
                                       # fail to *build*, which the harness would
                                       # report as COMPILE-ERROR (not a catch).
                                       # Only *our* interfaces count: anything under
                                       # a dotted directory or `_build/` is another
                                       # tree's (a `moon fetch`ed dependency lands
                                       # in `.repos/`), and restoring a file the
                                       # harness never snapshotted killed the whole
                                       # review with a KeyError — after 80 mutations
                                       # of work, with no log written.
python tools/validate_dependencies.py  # architecture drift detector: parses every
                                       # moon.pkg import, compares against the two DOT
                                       # diagrams in architecture/. Exit 0 if edges
                                       # match, 1 if drift (false or missing edges).
                                       # Examples and tools/ excluded by design.
python tools/validate_resolved_deps.py # asserts the RESOLVED dependency tree
                                       # matches the pins in moon.mod (every pin
                                       # resolves to exactly the version moon.mod
                                       # names). Exit 0 if they match, 1 if a pin
                                       # drifted or could not be resolved.
                                       # Transitive deps are listed, not asserted.
python tools/validate_readme_facts.py # README numerical claims (states, transitions,
                                       # phases, triggers, slots) vs source.
                                       # Prose is read as LOGICAL lines, not
                                       # physical ones -- a hard-wrapped
                                       # sentence used to escape the check.
python tools/validate_cli_faces.py    # asserts the three copies of the face
                                       # list agree: the bridge's faces(), the
                                       # CLI's match arms, and the CLI's usage
                                       # header -- plus the count the CLI's own
                                       # error message publishes, and the counts
                                       # both READMEs quote. Exit 0 if they
                                       # agree, 1 if they drift.
python tools/validate_iface_skip_lists.py # asserts the two .mbti skip lists are
                                       # one rule: the generator's
                                       # (tools/gen_iface_data.py) and the
                                       # scanner's (tools/ifacescan/scan.mbt).
                                       # They decide WHICH files the "snapshot
                                       # == disk" criterion compares, so a
                                       # disagreement makes it answer a
                                       # different question on each machine.
python tools/iface_skip_lists_control.py # positive control for that detector:
                                       # breaks the two sides apart in three
                                       # ways (a name only one side skips, the
                                       # dot-prefix rule gone from each side)
                                       # and requires the detector to go RED and
                                       # name the place, then restores the files
                                       # byte-for-byte.
python tools/readme_control.py        # positive control for the two README
                                       # criteria: breaks one number per case
                                       # and requires the criterion to go RED
                                       # and name the line, then restores the
                                       # file byte-for-byte (sha256).
python tools/pin_copies_control.py    # positive control for the pin-copy
                                       # detector: breaks the tree's own count
                                       # of its literals, splits a literal
                                       # across two lines, and leaves a stale
                                       # literal in a file that is not
                                       # staged yet; each must go RED and name
                                       # the place it caught, and the files
                                       # must come back byte-for-byte.
                                       # Wired into gate.yml — a detector whose
                                       # pattern is narrowed later would
                                       # otherwise stay green and toothless.
                                       # Its own source must hold no literal
                                       # and no count claim: it breaks both
                                       # kinds on purpose, so a string in the
                                       # control would be the thing breaking
                                       # the tree it is testing. So the count
                                       # it breaks is MEASURED (from the
                                       # detector's own output) and located
                                       # with the detector's own pattern, and
                                       # EVERY claim of it is broken — not
                                       # just the first: a control that broke
                                       # one claim would still pass if the
                                       # detector had been narrowed to look
                                       # at one place. A count written in the
                                       # control was the same rot one layer
                                       # up, and it went stale once: the case
                                       # stopped applying and vanished
                                       # instead of failing.
python tools/validate_pin_copies.py   # asserts every `package@version` literal
                                       # in the tracked tree equals the pin it
                                       # copies (moon.mod for a pinned package,
                                       # the resolved tree for a transitive
                                       # one). 60 literals, 19 files. Exit 0 if
                                       # they agree, 1 if any copy is stale.
node plugin/tools/validate-plugin.mjs  # plugin anti-drift (the harness prints
                                       # its own count — do not transcribe it:
                                       # TWO checks are skipped when run outside
                                       # a checkout, the two that count the wasm
                                       # test functions in the module tree): pin
                                       # SHA-256,
                                       # MCP handshake, 31 faces, face-count anti-drift,
                                       # test-count anti-drift (gates description must
                                       # state real wasm test count), version consistency
                                       # (plugin.json = server.mjs SERVER_VERSION),
                                       # content invariants, page-citation anti-drift.
```

- After changing dependencies in `moon.mod`, run `moon update` first.
- CI-equivalent gate before you finish: `moon check`, `moon test`, `moon fmt --check` all
  clean.
- **`moon fmt` cannot rewrite files in this sandbox** (in-place writes to existing files
  are denied; only the agent's file tools may modify them). To get canonical formatting,
  run `moon fmt --check` — it writes formatted copies under
  `_build/wasm-gc/release/format/<pkg>/<file>` — then diff each touched file against its
  copy (`git diff --no-index <file> _build/wasm-gc/release/format/<pkg>/<file>`) and apply
  the hunks with the file tools.
- `_build/` is a build artifact directory (gitignored); `pkg.generated.mbti` files are
  generated interfaces — never hand-edit them. `moon info`'s final copy step (overwriting
  the tracked `.mbti` files) hits the same sandbox denial as `moon fmt`; the workaround is
  the same: diff each regenerated package against its fresh copy under
  `_build/wasm/debug/check/<pkg>/<name>.mbti` and apply the changes with the file tools.
- Sandbox note: `moon update` and the first dependency download write to the MoonBit
  registry cache under the user profile (`~/.moon/registry`), outside this workspace; they
  may need elevated file access once. Everything else (build, test, run, format) works
  inside the workspace.

## CI (`.github/workflows/`)

- `gate.yml` runs on every push and PR; `publish.yml` runs on a `v*` tag and publishes to
  mooncakes. Both install the toolchain from `install/unix.sh` (NOT `install.sh`, which
  answers 403 even from a runner; and no `setup-moonbit` action — the one this used to
  reference is 404, which fails at *Set up job* before any step is named) and both run
  `moon update` first, because a fresh runner's registry index is empty and a warm local
  index hides that completely.
- **Both remotes must be pushed**: gitee is the daily remote, github is where CI runs. A
  tag pushed to gitee alone triggers nothing.
- `gate.yml` names every `+native` package explicitly (assertions via
  `moon test --target native`, entrypoints run directly), because the wasm target skips
  all of them — a wasm-only gate would silently never execute them, which is the same
  failure shape as "zero findings because it cannot see". It names **five** today —
  `cmd/coord`, `cmd/ifacescan`, `examples/sediment`, `snnref`, `tools/ifacescan`.
  **If you add a sixth `+native` package**, add it to `gate.yml` in the same
  commit, or its only execution will be somebody's terminal. (This line used to
  say "a sixth must be added", which reads as a pending chore for a package that
  does not exist — measured 2026-10-18: `grep -l '^supported_targets = "+native"'
  ** **/moon.pkg` returns five files.)
- Do **not** add `moon check --target native` to either workflow: it is red by design.
  `tools/ifacescan/moon.pkg` imports `moonbitlang/async` purely so its test file can hold
  `async test`, and moon's unused-package scan does not read test files, so that one
  package reports an unused import under `--deny-warn`. The default wasm-target
  `moon check` never sees it.
- Publishing needs the `MOONCAKES_RIANTR_TOKEN` secret, whose value is the **entire**
  contents of `~/.moon/credentials.json` (a JSON object, not the bare token), because
  `moon publish` reads that file rather than an environment variable. Only the repo owner
  can set it (Settings → Secrets and variables → Actions). Verify it without cutting a
  release: Actions → publish → **Run workflow** with `dry run` left at its default — that
  runs the gate for real and has the registry accept or reject the token, then stops.
  Every publish failure mode was measured rather than assumed: a malformed credentials file
  names the file and the parse position, a bad token answers `401 Unauthorized, detail:
  Invalid API token`, and **the exit code is 255 in all cases including the successes** —
  so assert on the `Server status:` line, never on the exit code.
- `moon publish` takes the version from `moon.mod`, not from the tag; the workflow asserts
  they agree and that the repository holds exactly one module.

## Living architecture (`architecture/`, `LIVING_ARCHITECTURE.md`)

The `architecture/` directory holds version-controlled architecture artifacts: system
models (Structurizr DSL), dependency graphs (Graphviz DOT), flow diagrams, deployment
topology, health reports, and evolution plans. `LIVING_ARCHITECTURE.md` is the contract —
it declares which invariants are CI-enforced and how to extend the system.

Six drift detectors run in CI on every push and PR:

- **`python tools/validate_dependencies.py`** — parses every `moon.pkg` import block,
  compares against `architecture/module-dependencies.dot` and
  `architecture/dependency-map.dot`. Reports false edges (in diagram, not in code) and
  missing edges (in code, not in diagram). `examples/*` and `tools/*` are excluded by
  design (they are intentionally absent from the architecture diagrams). Also checks that
  every DOT file carries a `// model-version: X.Y.Z` header matching `moon.mod`.
- **`python tools/validate_resolved_deps.py`** — asserts the **resolved** dependency tree
  matches the pins in `moon.mod`: every pin must resolve to exactly the version `moon.mod`
  names, and the root module to the version it declares. Transitive dependencies are listed
  but not asserted — we do not pin them, so they are not ours to claim. This exists because
  nothing else in the build checks the pins were honoured: `moon update` only refreshes the
  registry index, and `moon upgrade` is not a dependency command at all (see the Toolchain
  section). A pin that cannot be resolved makes this fail loudly rather than skip.
- **`python tools/validate_cli_faces.py`** — asserts the three copies of the same names agree:
  the bridge's `faces()` (returned in every reply, read by both plugins), the CLI's `match` arms,
  and the CLI's usage header — plus the subcommand count the CLI's own error message publishes.
  It also asserts the counts **the two READMEs quote** (31 faces / 37 subcommands): a quoted
  count is a copy, and a copy with nothing watching it rots. When a README quotes neither, it
  says so — "cannot see it" is not "it matches".
  Nothing compared them, so a face added to one and forgotten in another was invisible until
  someone typed the missing spelling. It found two real gaps on its first run: the `mbti`
  subcommand was missing from the usage header, and the CLI could not dispatch a face the
  bridge knew about.
- **`python tools/validate_pin_copies.py`** — asserts every `package@version` literal in the
  tracked tree equals the version it copies: the pin in `moon.mod` for a pinned package, the
  resolved tree for a transitive one (`riantr/moonbit_image`, which `riantr/snn_mbt` pulls in).
  There are 60 such literals across 19 files — both READMEs, `AGENTS.md`, the architecture DOT
  and DSL files, the package doc comments, the rendered face text, the plugin's face catalog and
  both skill copies — and nothing bound them to the pin. So bumping a pin, which the release
  policy does on every release, left the repository still saying the old version with a green
  gate. A version mentioned in words (`0.163.3 深用`, a deliberate feature-depth marker) is not
  a copy and is left alone. Two things it now also does, both paid for by real drift:
  it reads the tree with **whitespace removed**, so a literal that a hard-wrapped line splits
  in two is still one literal (it used to keep the newline, so such a literal was two strings
  and never matched — which is how `README.zh.mbt.md` kept naming
  `riantr/moonbit_static_analysis` at 0.4.33 after the pin moved to 0.4.39, in a
  **published** README, with a green gate); and it asserts the tree's own claim of **how many**
  literals it holds, because three places said 53 while the scan measured 56 — a count is a copy
  too. Note what that means for prose: a version named as a *bare number* (`0.163.3 深用`) is
  left alone, but one written as `package@version` is a copy of the pin and must equal it — so
  you cannot even quote an old version in that form.
  A third thing it does, and the reason the local gate and CI now agree: a **stale** literal is
  looked for in files that are not staged yet as well. `git ls-files` does not list them, so
  the blind spot was exactly the size of "the file you just wrote" — the local gate was green
  on a file that CI then found stale, because the file only became tracked when it was
  committed. The **count** stays over the tracked tree only: a number that moves with whatever
  happens to be lying in the working directory is not a fact about the tree.
- **`python tools/validate_readme_facts.py`** — parses both READMEs for numerical claims
  about states, transitions, phases, triggers and slots, and compares them against the
  ground truth extracted from source. Catches the drift where the model enums moved and
  the documentation did not. **Prose is read as logical lines, not physical ones**: a
  README hard-wraps its paragraphs, and the position × slot claim straddled two lines in
  the English copy — so the English README's numbers were never checked at all, while the
  Chinese copy was, only because it happened to fit on one line. A criterion whose result
  depends on where the text was wrapped is not a criterion. For the same reason it now
  reports a README that carries **no** such claim: "cannot see it" is not "it matches".
  It also counts the wasm test functions the way
  `plugin/tools/validate-plugin.mjs` does (same rule, or the two detectors would drift
  apart) and checks every test-count claim in a README against that — first against the
  other claims **in the same file**, because published 0.1.31 shipped 205 in one place
  and 209 in another while this detector reported everything matched. When no `*_test.mbt`
  is visible it prints SKIP, never a finding: "cannot count here" is not "zero tests".
  Keep scratch trees **out of the repo root** — it counts every `*_test.mbt` under it.
- **`node plugin/tools/validate-plugin.mjs`** — the harness prints its own count; **do not
  transcribe it into prose**, because the number moves with every check added. That is
  exactly how the "28 faces" description and a "28 checks" line here both went stale while
  everything was green. It covers: the pin SHA-256, a real MCP handshake, all 31 faces,
  face-count anti-drift, test-count anti-drift (the `pyroduct_gates` description must state
  the real wasm test count), model-fact anti-drift, version consistency (`plugin.json` =
  `server.mjs` SERVER_VERSION), content invariants, and a page-citation anti-drift rule.
- **`python tools/validate_iface_skip_lists.py`** — asserts that the two `.mbti` skip
  lists are the same rule: the generator's (`tools/gen_iface_data.py`) and the
  scanner's (`tools/ifacescan/scan.mbt`). They are two copies of one decision, and the
  decision is *which files the "snapshot == disk" criterion compares*. Measured
  2026-11-24: a fetched dependency tree (`.mooncakes/`, gitignored — the toolchain's
  extraction root; `moon fetch` drops one in `.repos/`) brought 67 extra `.mbti`
  files, so the local gate saw 88 files and CI saw 21 — the same commit, two
  different answers. Both sides now skip every dot-prefixed directory, and this
  detector holds them to that.

All seven are in `gate.yml` (every push/PR) and `publish.yml` (before release). A drift
failure is a CI failure — it cannot merge.

On top of the seven detectors, `gate.yml` and `publish.yml` also run the **positive
controls** for the pin-copy detector (`python tools/pin_copies_control.py`) and for the
skip-list detector (`python tools/iface_skip_lists_control.py`). A detector
is only worth its teeth if something proves it still has them, and a green run says
nothing about that: a later edit that narrows the detector's pattern would leave the
job green and the drift unwatched. The control breaks one thing per case, requires the
criterion to go red **and name the place it caught**, and requires the file back
byte-for-byte.

When you change a `moon.pkg` import, update the DOT diagrams. When you change the test
count or add/remove a face, update the plugin descriptions. The validators catch it if
you forget.

## Toolchain

The formatter moves between moon versions, so a release can turn `moon fmt --check` red
with no edit of your own — moon 0.1.20261012 began writing the `Int` alias as `Int32`.
When that happens: measure the scope first (it is usually a single alias rewrite across
many files), apply the canonical copies under `_build/<target>/release/format/`, and
**prove behaviour is unchanged** by hashing several rendered faces before and after. Do not
assume "type alias, therefore cosmetic" — measure it, the same way any other rewrite is
measured.

### `moon upgrade` is not a dependency command

`moon upgrade` upgrades the **toolchain** (the MoonBit compiler itself) — `moon upgrade
--help` says "Upgrade toolchains", and `--dev` installs the latest development build. It is
*not* the way to move a dependency pin. The three commands are easy to confuse, so:

| command | what it actually does | touches `moon.mod`? |
|---|---|---|
| `moon update` | refreshes the **registry index** | no |
| `moon upgrade` | upgrades the **toolchain** | no |
| `moon add --upgrade <pkg>@<ver>` | moves a **dependency pin** | yes |

So `moon update` and `moon upgrade` in CI would do nothing for the pins — and `moon upgrade`
would move the compiler under the release, which is exactly the drift the `MOON_VERSION`
assertion in the workflows exists to catch. The only command that changes a pin is
`moon add --upgrade`, and it belongs in a developer's working tree, never in CI: a gate that
auto-bumped pins would test something other than what the tag publishes.

Because nothing in the build checks the pins were honoured, `tools/validate_resolved_deps.py`
asserts the resolved tree against them (see the drift detectors above).

### moon 0.1.20261028 removed `moonbitlang/core/abort` (migrated 2026-10-30)

The tree was measured on **moon 0.1.20261023** until 0.1.20261028 came out — and that
release **removed the `moonbitlang/core/abort` package**: `abort` is a compiler builtin
now (the new `lib/core/builtin` calls it unqualified). The tree imported that package in
`cmd/main/moon.pkg` and `cmd/coord/moon.pkg` and called `@abort.abort(...)`, so on the new
toolchain **every `moon` command failed before it did anything**:

```
Error: Failed to calculate build plan
  1: Cannot find import 'moonbitlang/core/abort' in riantr/pyroduct/cmd/coord@0.1.33
```

**The pinned toolchain could not be kept** — *a conclusion withdrawn on 2026-12-12: the 403
belongs to the moon date-version, which is not a path component of the artifact URL. The
pinnable identifier is the core build version; see "moon 0.1.20261207" below.* Every
*date-versioned* install path answers 403 — `cli.moonbitlang.com/binaries/0.1.2026xxxx/…` —
including for the version being released (measured 2026-10-30). `binaries/latest` answers, so
the tree has to be measured on whatever is newest, and the `MOON_VERSION` assertion in the
workflows is what turns that into a loud failure instead of a silent one. CI run
`41071354720` is the measured example: it died at "Install moon" with
`this tree was measured on moon 0.1.20261023; the runner has 0.1.20261028`, before
reading a single repository file.

**What the migration was** — six lines of substance:
- drop `"moonbitlang/core/abort"` from `cmd/main/moon.pkg` and `cmd/coord/moon.pkg`;
- call `abort(...)` unqualified instead of `@abort.abort(...)` (both sites already
  `eprintln` the human-readable message first, so the behaviour is unchanged);
- bump `MOON_VERSION` to `0.1.20261028` in `gate.yml` **and** `publish.yml`.

**What it did not touch**: the generated interfaces do not move (`moon info` produces no
diff), so `audit/iface_data.mbt` and the `tools/ifacescan` expectations stay valid;
`moon fmt --check` stays clean; the suite stays green and the five native packages stay
green.

**The bundle was deliberately NOT re-pinned.** `plugin/vendor/BUILD.json` still records the
0.1.20261023 build and the vendored `jsoncli.js` is still that bundle — correct, because
`builtWith` is a *provenance* record of the artifact rather than a copy of a pin, and the
model it embeds did not change (the migration touched `cmd/main` and `cmd/coord`, which
are not part of `cmd/jsoncli`). CI never asserted those bytes anyway:
`tools/ci_plugin_gate.sh` builds a fresh bundle and demotes sha/bytes to a warning while
keeping the behavioural suite fatal — "Do not 'fix' this by re-pinning from CI". The next
release's `update-bundle.mjs` run will re-pin it and bump the plugin version; that belongs
to the release, not to a toolchain move.

### moon 0.1.20261119 deprecated `derive(...)` (migrated 2026-11-24)

The tree was measured on **moon 0.1.20261028** until 0.1.20261119 came out — and that
release **deprecated the `derive(...)` syntax**: the trait derivation moved from
`} derive(Eq, Debug)` after the declaration to `#derive(Eq, Debug)` **before** it. The
compiler reports it as `deprecated_syntax`, so `moon check --deny-warn` promoted **47
warnings to errors** across 21 files, and the new formatter rewrote all **49** derive
sites in **22** files (two of them are `derive(Eq)` next to a hand-written
`extend ... with Eq`, which the compiler does not warn about).

This time the failure was **loud** rather than fatal — the tree still compiled — which is
worse in one way: a red gate that only shows up when someone runs the gate. The
`MOON_VERSION` assertion did its job: CI would have died at "Install moon" with
`this tree was measured on moon 0.1.20261028; the runner has 0.1.20261119`.

**What the migration was**:
- apply the formatter's canonical copies over all **49** `derive(...)` sites in **22**
  files (`python tools/apply_fmt.py`);
- regenerate the tracked interfaces (the `.mbti` files carry `#derive(...)` now);
- bump `MOON_VERSION` to `0.1.20261119` in `gate.yml` **and** `publish.yml`;
- bump `riantr/moonbit_static_analysis` from `0.4.39` to **`0.5.3`** — the two are
  **coupled**: 0.5.3's README states its floor is *moon 0.1.20261117 or later*, so the
  analyzer cannot be upgraded before the toolchain, and the toolchain cannot be claimed
  while the analyzer pin is still 0.4.39.

**What it did not touch**: no `Int` → `Int32` rewrite happened here (this tree already
used `Int32`); the rendered faces are **byte-identical** before and after — 12 faces
hashed, 12/12 unchanged — and the wasm test count stayed **250**. The public interface
surface is unchanged too: stripping the derive annotations from the old and new
`.mbti` files leaves them identical for all 7 packages, so the rewrite is syntactic
only.

**Three traps this migration walked into — all of them cost real time, so they are
written down:**

1. **`moon fmt --check` aborts partway, and the copies it leaves behind are stale.**
   moonfmt shells out to `git --no-pager diff --color=always --no-index <src> <copy>`
   and treats a **non-zero exit as "failed to execute"** — but git's `--no-index` diff
   exits **1 when the files differ**, which is exactly the case moonfmt is reporting.
   So the run dies on the first file that needs formatting and leaves the remaining
   canonical copies under `_build/<target>/release/format/` **from an earlier run**.
   Measured: the first attempt refreshed 16 files and left 6 stale, and `apply_fmt.py`'s
   "copy is older than the source" guard would then have skipped those 6 — a **partial
   migration** that still fails `moon check --deny-warn`. The fix is a `git` shim on
   `PATH` that forces exit 0 for `--no-index` diffs and forwards everything else; with
   it the run completes all 131 tasks. **Always check the copy count and the mtimes
   before applying** — the copies, not the exit code, are what you are about to trust.

2. **A fetched dependency tree changes what the disk holds.** The dependency is
   fetched into `.mooncakes/` (gitignored) the moment the build runs — that is the
   toolchain's extraction root; `moon fetch` drops one in `.repos/` — and it ships its
   own `.mbti` files. The `.mbti` snapshot generator and the scanner both walked the disk
   and took **67 extra files** from there: 88 `.mbti` in the criterion's universe,
   **21** of them ours. The criterion is "snapshot == disk" in **both** directions, so
   the local gate went green with an 88-row snapshot while CI — which has no fetched
   tree — would have compared 88
   rows against 21 files and gone red. **A count that moves with whatever is lying in
   the working directory is not a fact about the tree.** Both sides now skip every
   dot-prefixed directory (a rule, not a list of names), and
   `tools/validate_iface_skip_lists.py` holds the two sides to that one rule; its
   positive control is `tools/iface_skip_lists_control.py`.

3. **A reader that insists on the old spelling stops seeing the table.**
   `tools/extract_model_facts.py` matched enums as `enum X { ... } derive`, so the
   migration made it fail with "Could not find enum SubjectState" — the extractor had
   stopped reading the *model* because a piece of *syntax sugar* moved. The derive
   annotation is now not part of the pattern at all.

The same class of defect showed up in the **test count**: the plugin harness and
`tools/validate_readme_facts.py` counted wasm test functions by walking the filesystem,
and the fetched dependency tree carries **4675** test functions of its own — so the
harness reported 4925 where the truth was 250, and the number it reported depended on
whether the analyzer had ever been run on that machine. Both now count the module's own
tracked files (plus untracked-but-not-ignored ones), so the answer is the same on every
machine: `git ls-files` decides what is ignored, and this script does not re-implement
an ignore matcher.

### moon 0.1.20261126 (migrated 2026-12-05)

The toolchain moved under the tree again: moon 0.1.20261126 (build `ccd306a`, 2026-11-26)
brings moonc **v1.0.0-rc1**+3c0520448, where the tree had been measured on moon 0.1.20261119
with moonc v0.10.22+124d61d05. This time the move did not announce itself through a
deprecation — the tree still compiles clean — but it did announce itself through **CI**: the
"Install moon" step downloads `latest`, the runner got 0.1.20261126, and the `MOON_VERSION`
assertion fired with *"this tree was measured on moon 0.1.20261119; the runner has
0.1.20261126"*. That is the assertion doing its job: the gate went red with a message naming
both versions instead of quietly changing what "the gate passed" means.

**The pin cannot be kept, and that is not a workaround.** *(WITHDRAWN 2026-12-12 — read the
rest of this paragraph only as the reasoning of the day. The install script *does* take a
version, and the versioned artifact path it builds is reachable: the identifier the server
serves is the **core build** `X.Y.Z+hash`, not the moon date-version. The 403 below was
measured on `binaries/0.1.2026xxxx/`, a path that does not exist. See "moon 0.1.20261207".)*
The install script *does* take a version — `MOONBIT_INSTALL_VERSION`, or the version as the
first argument, which becomes `binaries/$version/moonbit-$target.tar.gz`. The *date-version*
form of that path answers 403: re-measured 2026-12-05, `binaries/0.1.20261119/…` and
`binaries/0.1.20261126/…` both answer **403**, while `binaries/latest` answers **206**. The
local toolchain manager publishes *channels* (`latest`, `nightly`) rather than a moon version,
which is why chasing `latest` was the only route used at the time — which is why
`MOON_VERSION` is an **assertion about what was measured**, not a download instruction.

**What it did not touch**, measured rather than argued:

- **The formatter's scope is zero files.** The tree was formatted by 0.1.20261119 and
  `moon fmt --check` under 0.1.20261126 changes **nothing** — 106 canonical copies written, 0
  diffs. So the "formatter moves between versions" hazard above did not fire this time. The two
  files this change added were checked against **both** formatters, and they agree.
- **The analyser pin did not move with it.** The analyser then pinned (0.5.3, moved later the
  same day — see the next section) states a floor of moon 0.1.20261117 or later, which
  0.1.20261126 satisfies, and the `audit` face — the one face that *runs* the analyser —
  renders under moonc v1.0.0-rc1. The coupling rule ("a dependency's stated floor gates the
  order") gates the analyser *upward*; a toolchain that moves forward under a satisfied floor
  is not a coupled migration.
- **The tests and the faces are the same.** 253/253 wasm on both toolchains, the five native
  packages green on both, and all 31 rendered faces byte-identical before and after this
  change on both.

**The bundle had to be rebuilt, and that is the visible part.** `cmd/jsoncli` imports
`coordinator`, so the shipped snapshot embeds the compiled module: the bytes move with the
toolchain, not only with the fix (1908379 bytes, sha `475fbd5a81a8…`, builtWith
`moon 0.1.20261126 / moonc v1.0.0-rc1+3c0520448`). The rule is unchanged — the artifact is
built by the toolchain the tree pins, so CI can reproduce it — but it means a toolchain move
and a code change cannot share one bundle: the bundle would otherwise say it was built against
a tree that no longer exists. `tools/ci_plugin_gate.sh` builds a fresh bundle and demotes
sha/bytes to a warning while keeping the behavioural suite fatal, so the pin is never
"fixed" from CI — it is re-pinned from the checkout, on purpose.

### The analyser pin moved the same day: 0.5.3 → 0.6.1 (2026-12-05)

A QA pass with `moonx riantr/moonbit_static_analysis@latest` found what the section above
could not see: **the pinned analyser could not read this tree.** On the same sources,

```text
pinned 0.5.3   PARSED 129/130 (99.2%)  PARTIAL ./evolution/gate.mbt
               read up to line 127, 2 after it not shown
               actionable=1  notices=519  unreliable=2  unchecked=2407
latest 0.6.1   PARSED 130/130 (100.0%)
               actionable=1  notices=521  unreliable=0  unchecked=2407
```

`evolution/gate.mbt` is **204 lines**, so the unread tail was lines 128–204 — the score,
the constitutional check, the backdating branch. **An unreadable file is not a finding, it
is a silence**, and it was this tree's entire unreadable count. The construct is one line,
`gate.mbt:127`:

```moonbit
let (objective, causal) : (Objective, CausalPlan?) = match criterion {
```

**The fix was released for exactly this line, and it says so.** 0.5.4's increment 0640
("a `let` pattern could carry a type annotation, and three of the four paths never asked")
took pyroduct's `evolution/gate.mbt` as its corpus shape — the test file quotes the line
verbatim — and the changelog records the measurement both ways: with the parser change
reverted `UnusedParam=1339`, in place `1338`. The defect was an **entry point, not a
rule**: the plain binding path had read an annotation for years, but the tuple / struct /
constructor *pattern* paths went straight from the pattern to `expect(TAssign)`.

**The re-pin does not move any verdict, and that is measured, not assumed.** A
file-by-file hash comparison of the two published zips (572 files → 591 files):

- **527 files byte-identical**, 45 changed, 19 added;
- the **four judgment files are unchanged** — `statecheck.mbt` (`b4348fc6f42d`),
  `report.mbt` (`c10ebe28dc1a`), `core.mbt` (`6f6ee3ef6d30`), `moonfiles.mbt`
  (`a9225d1f3b84`) — plus their four `pkg.generated.mbti`: **eight files, all
  byte-identical**;
- what changed is the **reading layer**: `parser.mbt`, `ast.mbt`, `interp.mbt`,
  `pipeline.mbt`, plus a new `types/typegraph.mbt`.

So the four findings the `audit` face reports as 已知设计 are the *same four*, read by
byte-identical code, and the face differs only in the two version strings it quotes —
measured by rendering all 31 faces from the source and from the shipped bundle.

**Every number in the QA reconciles, and each delta belongs to one change.** The re-pin
added **2 notices and 0 unchecked calls**; both notices are in `evolution/gate.mbt`, at
**line 127** (the annotated `let` pattern) and **line 162** (an `if` expression) — lines
that used to sit in the unread tail. They are `MSA-001` notices saying *"it was read but
not analysed"*, which is the analyser's own discipline: a skip is recorded so a reader
cannot come away believing it was checked. `unreliable` 2 → 0 is the same fact seen from
the other side.

**The one actionable finding was a false positive, and flattening it was the fix.** 0.6.1
reported `src/algebra.mbt:160 UnusedLocal 'classes'`; `classes` *is* used, inside a
doubly-nested interpolation with an `if` in it. Hoisting the interpolation made it
`actionable=0`:

```moonbit
let is_min = ...                                    // were inline
let twins = classes.join("；")
let mut detail = "没有两个位置共享同一个未来轮廓"
if !is_min {
  detail = "三对孪生（成双是设计）：\{twins}——…"
}
```

Readability was the point; the analyser's silence was the receipt. The rendered `algebra`
face is **byte-identical** before and after (2188 bytes, sha `733bddaa115d41df`), because
no value and no string moved. The flatten added **3 unchecked calls, all in that file**
(39 → 42, and 2407 → 2410 tree-wide) — named bindings are call sites, and named call sites
are counted.

**The bundle and the plugin moved with it.** The `audit` face quotes the analyser's
version, so the shipped snapshot was stale the moment the pin moved. Re-pinned from the
checkout: **1908327 bytes, sha `f3b7ed99b0b0…`**, still
`moon 0.1.20261126 / moonc v1.0.0-rc1+3c0520448`. Plugin SemVer **0.3.10 → 0.3.11**
(`plugin.json` = `SERVER_VERSION`, as the validator requires).

**Final QA on the finished tree:** `PARSED 130/130`, **`actionable=0`**, `unreliable=0`,
`withheld=0`, 521 notices — all of them accounted for: 431 aggregated by kind, plus 90
printed, being 74 `ParseError` subset notices and 16 `UndefinedName` notices that are all
`@dml.*`. `riantr/moonbit_doubleML` ships **0** `.mbti`, so those names are a visibility
limit of the artifact, not a defect in this tree.

### moon 0.1.20261207 (migrated 2026-12-12)

The toolchain moved under the tree a fourth time, and this time it cost a red run before
anyone looked: moon 0.1.20261207 (build `454d7df`) brings moonc **v1.0.0-rc2**+ca74ebe6d,
where the tree had been measured on 0.1.20261126 with moonc v1.0.0-rc1+3c0520448. The push
that only re-pinned doubleML and async therefore failed in 16 s at *Install moon* with
`this tree was measured on moon 0.1.20261126; the runner has 0.1.20261207` — the assertion
doing its job on the very commit that believed it was touching dependency pins only.

**Policy, stated once so it stops being re-litigated: always follow the latest toolchain, and
`MOON_VERSION` always names it.** No old build is held. The tree is measured on what the
runner will actually get, and the pin moves in the same commit as the toolchain.

**What it did not touch, measured rather than argued.** Unlike the `derive(...)` move this one
carried no deprecation, and the formatter did **not** move with it:

- `moon check --deny-warn` clean, with no new warnings;
- `moon fmt --check` **zero files differ** — 131 packages formatted, 0 diffs;
- **253/253** wasm, the same number as on 0.1.20261126;
- all five `+native` packages green (snnref 2/2, tools/ifacescan 4/4, three entrypoints exit 0);
- **all 31 faces byte-identical** — including the *rc1-built bundle* against *rc2 source*
  renders, which is the strongest form of the statement: rc1 → rc2 changed no rendered output.

**The bundle had to be rebuilt, and that is where the move becomes visible.** rc2 emits
different code for the same source: **1910144 bytes** (was 1908327, +1817), sha
`d3a85c093ffc…`, `builtWith moon 0.1.20261207 / moonc v1.0.0-rc2+ca74ebe6d`. Plugin SemVer
**0.3.12 → 0.3.13**.

**A CORRECTION, because the premise every earlier move inherited was wrong.** The workflow
comments and the two sections above say the same thing: the install cannot name a version,
because every versioned path under `cli.moonbitlang.com/binaries/<version>/` answers 403, so
"there is no reachable source for a named toolchain". The 403 is real; the **identifier** was
wrong, so the probe asked for a path that does not exist:

```text
binaries/0.1.20261207/moonbit-linux-x86_64.tar.gz          403   <- date-version: not a path
binaries/latest/moonbit-linux-x86_64.tar.gz                 200
binaries/1.0.0-rc2+ca74ebe6d/moonbit-linux-x86_64.tar.gz    200, 103 437 072 bytes
cores/core-1.0.0-rc2+ca74ebe6d.tar.gz                       200, 2 971 498 bytes
```

The version the server serves is the **core build version** (`X.Y.Z+hash`), and the installer
already percent-encodes `+` as `%2B` itself, so a pinned install is reachable via
`MOONBIT_INSTALL_VERSION`. It is **not used**, by the policy above — but "impossible" had to be
withdrawn, because it made a real capability look absent across three migrations. (The first
probe here also used `moonbit-x86_64-unknown-linux.tar.gz`; the installer's target is
`linux-x86_64`. Two wrong path shapes, one wrong conclusion — the same failure shape the
`.mbti` skip-list detector exists to prevent.)

## MiniMax Code plugin (`plugin/`)

The module ships as a local MiniMax plugin. `plugin/` is the source of truth; the
installed copy in the Desktop data dir (`~/.minimax/plugins/pyroduct-model/`) is what the
runtime loads, and the two are kept in agreement explicitly:

```console
node plugin\tools\sync-install.mjs push            # repo -> installed copy (install step)
node plugin\tools\sync-install.mjs pull            # installed copy -> repo (capture edits made there)
node plugin\tools\sync-install.mjs push <checkout> # install, then rebuild + re-pin + regression
```

- Editing the plugin means editing `plugin/`, then pushing. If you edited inside the data dir
  instead, `pull` first. Never hand-maintain both trees: `push`/`pull` delete files the source
  no longer has, so a rename cannot leave a stale `server.mjs` or skill reference behind.
- `plugin/vendor/jsoncli.js` is a build artifact (gitignored). It is produced by
  `moon build --target js` and pinned by SHA-256 in `plugin/vendor/BUILD.json`; `push` refuses
  to install when the recorded hash and the file disagree. Refresh it with
  `node <installed>\tools\update-bundle.mjs <checkout>`, which also rewrites the pin from
  `moon.mod` and re-runs `tools/validate-plugin.mjs`.
- After any plugin change run the package's own net: `node <installed>\tools\validate-plugin.mjs`
  (the harness prints its own count, and **do not transcribe it into prose**: the number moves
  with every check added, which is exactly how the face count in
  the tool description went stale unnoticed). What it covers: the pin, a real MCP handshake, all
  31 faces, the model-count invariants including `audit`'s 「未预期 0 条」 tripwire, a face-count
  anti-drift rule over the tool *description* (it once read 28 while the catalog rendered 31,
  with everything green), a page-citation anti-drift rule, and a positive control that fires the
  checkout guard. The plugin's SemVer in `.minimax-plugin/plugin.json` is independent of the
  module's `moon.mod` version — bump it by hand, **and bump `SERVER_VERSION` in
  `plugin/server.mjs` with it**: a check asserts the two agree.
- The plugin holds **no authoritative model facts**: every fact it *reports* comes from
  the module through `cmd/jsoncli`. It does, however, *quote* facts — in the face
  catalog, in the tool description, and in the dependency versions it names — and a
  quote is a copy that can go stale. Three mechanisms hold them:
  - **model facts** (34 位置 · 53 迁移 · 11 阶段, 49 触发 → 8 槽, 272/228 组合,
    31 块): the harness checks the catalog against the recorded facts, *and* the
    content invariants require the module's own output to still print them.
  - **the `multi` rule range** (`R1–R14`): no pin — the harness derives it from the
    module's output and compares it against the catalog **and** the tool description.
    It had already drifted once (catalog said `R1–R12`, module printed `R1–R14`).
  - **dependency versions** (`riantr/moonbit_doubleML@0.164.71`): every
    `package@version` literal in the tree is held against the pin by
    `tools/validate_pin_copies.py`.
  So the rule is: a fact the plugin *quotes* must first exist in the module (change
  the module, then the quote); a fact the plugin *reports* must come from the bridge,
  never from a copy pasted into the plugin.
- A live MCP server keeps the old code until it restarts, so a description fix shows up in the
  next session, not the current one.
- **The bundle's SHA-256 says WHICH bytes were pinned, not WHAT they were built against.**
  `vendor/jsoncli.js` embeds the module, so it embeds the module's *dependencies* too — the
  bundle shipped in 0.1.35 was built while a stale fetch of the analyzer was on disk, and it
  carried the old audit library's `0.4.39` inside it while the repo pinned the newer one.
  (Written as a bare version on purpose: a version written as `package@version` is a copy
  of the pin, and the detector would hold *this* sentence to the pin it names.)
  Nothing objected: the pin matched the file, the file matched the pin, and the gate was
  green. The version strings *inside* the artifact are the evidence of what it was built
  against, so read them: `rg -o '0\.(4|5)\.[0-9]+' plugin/vendor/jsoncli.js`. A bundle that
  does not match a fresh build is stale, and `node plugin/tools/update-bundle.mjs <checkout>`
  re-pins it (build → copy → rewrite → validate, 43 checks).

## Layout

| Package | Unit | Contents |
|---------|------|----------|
| `src` | one subject | Subject state machine (34 states · 53 transitions · 11 phases) + drive slots (8, `slot.mbt`) + step contract (`loop.mbt`: `step` → 迁/守/未定/同归/无路, `step_by_trigger` for trigger granularity, `candidates` as the single source for "what can happen here", `Outcome::forks_from` for programmable branching at 未定, `expand` for all continuations of a slot script, `after_open` for all positions reachable after an 未定 without presuming the next slot, `open_points` listing the 5 未定 points, `Trace::detailed` per-step provenance) + adjacency index (`index.mbt`) + durability manifest (`durability.mbt`) + rendering (`render.mbt`: report/dot/mermaid/nested/journey) + spec export (`spec.mbt`: machine as JSON data, `spec_vocabulary` anti-drift; port of python-statemachine's io/neutral-IR, direction inverted for data-as-code) + pathsum & properties (`paths.mbt`: tropical `min_steps`/`distance_to` — the road-to-tranquility ladder; `is_deterministic` per-trigger, `is_acyclic` = false by design; port of FiniteStateTransducers.jl's shortest_distance/properties, marked 模型整理) + machine algebra (`algebra.mbt`: operator mapping, main-line decomposition via `course()`, partition-refinement `minimal_quotient` — 31 blocks = course length with three designed twin pairs 无忆≡无筹/紧迫≡疏离/受赏≡畏怖; port of Ragel's minimization, marked 模型整理) + Petri net face (`petri.mbt`: places=34 states, transitions=53 table rows (one-to-one, token-conserving), immutable `PetriMarking` with `enabled`/`fire` returning Consume/Produce effects, multi-token concurrency demo, 未定 = structural conflict, coloring = genome with `petri_coloring_status()` stating the boundary and a test locking the claim; port of CarlAdam's marking/occurrence semantics, marked 模型整理) + Aho-Corasick face (`aho.mbt`: the 49 trigger sentences as a keyword trie with failure links and output merging — 失败链 = the algorithmic form of remembering (fall back to the longest shared past), textbook-example tests; port of pyahocorasick, marked 模型整理) + Büchi face (`buchi.mbt`: the machine read as an ω-automaton — no finals + the R11 re-entry loop make the natural acceptance condition Büchi's (recurrence of 宁静); nonemptiness via lasso, liveness potential via distance_to, 11 stall self-loops: 10 rejecting (structure does not enforce liveness — fairness lives in the genome) + 宁静's own 静待下一刻 loop as the one accepted stall; marked 模型整理) + **contract layer** (`contract.mbt`: DbC contracts with precise evaluation points — 整机 1×2 / 阶段 11×1 / 位置×槽 272×1, `receipt_matches` = the receipt must name *exactly* the table's edges (a `Block` claims a gap that really is one), `check_contracts` fail-closed, `contracts_well_formed` pins each check to its evaluation point; trace coverage (`row_coverage`/`course_coverage`) over the 53 table rows — which rows no walk ever touched; the 「事前」 point is left empty on purpose and says why: this model has no guards, so there is no failing pre-condition to check; port of Sismic's contract-and-coverage discipline, marked 模型整理) |
| `multi` | two subjects | Normative rules R1–R14, `TruthRegime`, claim schemas, `encounter` verdicts + **normative formalization** (`deontic.mbt`: R1–R14 as a rule base — strict vs defeasible strength, **precedence (soft) and defeat (hard) kept apart** (R9's 信仰商谈 exception is a defeater, not an ordering — priority cannot say 「除非」), `derive_chain` producing a machine-readable derivation chain (fired / defeated / outranked / accepted); the verdict still comes from `encounter` — the chain is an independent reading, and `agrees_with_encounter` holds the two copies together; every R code is classified as verdict-bearing or background; port of defeasible logic + ASPIC+, marked 模型整理) |
| `group` | one group | Emergence state machine (20 states), member config → group state, R7 write-back; **execution contract** (`loop.mbt`, 0.1.27): no drive slots, so the trigger *is* the driver — `step(state, trigger)` → 迁/守/未定/无路, `walk`, `open_pairs`, `no_dead_end`; the table holds exactly one **one-trigger-two-destinations** pair (`Converging × Attention` → 共语 or 商谈) which the machine reports as `Open` rather than picking — a data question for the author, not for the machine |
| `society` | one society | Two-level social model from the thesis (13 states), lifeworld vs. system; **execution contract** (`loop.mbt`, 0.1.27): same four receipts, and `one_edge_per_trigger()` asserts the table is trigger-deterministic, so `Open` is unreachable there (arm kept as the landing place if the table ever changes) |
| `ml` | — | From-scratch DoubleML (PLR, cross-fitting, orthogonal scores, inference), RNG, linear algebra |
| `evolution` | one agent | `Genome`, mutations, `Objective`, update gates (weighted or DoubleML-based), append-only `Ledger` read as a **tree** (0.1.31: `roots`/`children`/`depth`/`ancestry`/`leaves`/`height`/`lineage`, plus two separately-asserted invariant sets — `tree_faults` structural, `descent_faults` genetic: every non-root's parent must be a root or an accepted trail and differ from it by exactly one mutation; `SubjectCycle::ledger` is structural-only by design, since it logs one of its two F_t per round); heredity; subject cycle (`cycle.mbt`: `run_cycle` drives `@sm.step` by slot and judges 修习/开放 candidates through the gate); decision memo (`replay.mbt`: one judgement per (parent, candidate) pair per cycle, repeats annotated 同判·不重裁); backdating (`gate.mbt`: zero-diff candidates → Tie without re-running the estimator); intuition reading (`intuition.mbt`: memo read as background-intuition repository, marked 模型整理); soft association for 未定 (`association.mbt`: JPDA-flavoured β weights + entropy over co-existing candidates — argmax-consistent with the 两诚 hard rule, diagnostic only, no sampling; port of PDA-JPDA, marked 模型整理) + **gate audit** (`audit.mbt`: `gate_fingerprint` pins the ruler a verdict was cut with — including the DoubleML arm's seed, which decides the data and hence the ruler; `replay_gate` re-judges from the ledger's sealed inputs and compares, failing closed when the ruler moved, the verdict disagrees, or the ruler was never recorded; port of @metaharness/flywheel's gate-fingerprint + seal-and-re-run discipline, marked 模型整理) |
| `coordinator` | research agents | Tasks/artifacts, planning, external evidence by confidence interval, content memory, credit, deliberation/decision split, replayable runtime + **deterministic replay** (`replay.mbt`: FNV-1a content fingerprint, `repeat_gate` runs the same plan twice and compares, `Runtime::repairs` = the degradation ledger — every forced guess during restore is *named*, and `restore` is fail-closed: a checkpoint that no longer matches its fingerprint says so instead of restoring into a plausible-but-wrong runtime; port of SDYJ_Multi_Agents' record-and-replay, strengthened) |
| `dmlref` | — | Cross-check of our DoubleML against `riantr/moonbit_doubleML@0.164.71` |
| `causal` | one dataset | 0.163.3-deep diagnostics (read-only, data from the state machine): sensitivity (Cinelli–Hazlett `rv = \|θ̂\|/max_bias`), multiple-testing correction (BH/Bonferroni — naive OLS also passes, significance ≠ evidence), BLP heterogeneity (residualized treatment × centered covariates, HC0 se; d̃ recovers θ̂); marked 模型整理 |
| `audit` | one machine | Three-lens static audit of the real subject machine (`riantr/moonbit_static_analysis/src/statecheck`; the library's moon.mod names pyroduct its reference consumer): real tables → plain-data `MachineSpec` → structural (states are bindings) / type (slots placed, no silent Block) / behavior (course abstractly executed) lenses; findings split 已知设计（无忆／无筹 only-exit, verified 0.4.39）vs 未预期（must stay 0 — live tripwire）; marked 模型整理. 0.2.0 起另加**接口面**（`mbti.mbt`）：把本仓库**自己的** `pkg.generated.mbti` 交给库的 `src/moonfiles` 审（重复签名／畸形行／未知类型引用）。wasm／JS 读不了盘，故真扫靠 `iface_data.mbt` 这份**内嵌快照**（由 `tools/gen_iface_data.py` 逐字节生成）；正控是三段坏片段必被抓 + 干净样本必为 0 |
| `audit` fleet + mutants | two more machines | 0.1.28: the same three lenses over the group machine (20 states · 44 transitions · 397 无路) and the society machine (13 · 28 · 206) — `fleet.mbt`. Two 口径 differ and are stated up front: **no drive slots** (the trigger *is* the driver, so lens 2's slot layer is skipped via an empty `slot_names`) and **no terminal** (`no_dead_end` holds everywhere; filling one would misreport 不封闭 as a defect). 未预期 is 0 with a known-design exemption opened on **exactly one cell** (`Converging × Attention`, key-matched on machine+state+trigger, not on the family) — measured, not assumed. `mutants.mbt` is the standing answer to "can it even see?": 3 machines × 6 breakages = 18, each must be caught **and** report the expected family; `split_fleet`/`probe_finding` exist so the layering itself is testable (three narrowness criteria cover the exemption); marked 模型整理 |
| `snnref` | one experiment | Spike-sediment experiment (native only): 49 triggers → Poisson spike trains with slot-correlated rates → Gerstner STDP (CSR, library defaults) → does the sedimented weight structure recover the 8-slot partition? Means, hit rate vs. chance baseline, per-slot table; marked 模型整理 |
| `viz` | — | Presentation-only: all three state machines as Mermaid `stateDiagram-v2` source plus one self-contained HTML page (`page()` embeds all three plus the subject machine's nested view — 11 phases as composite states — and the demo journey view with styling for now/gap/undecided; mermaid.js CDN loaded at view time — build/run stay offline). Delegates to the per-machine renderers; declares ASCII node ids with Chinese labels everywhere |
| `cmd/main` | — | wasm CLI (36 named subcommands, incl. `all`, + the default report) |
| `cmd/coord` | — | native CLI with real disk I/O (`supported_targets = "+native"`) |
| `cmd/ifacescan` | — | native CLI entry for the `.mbti` scan — **deliberately not** a `cmd/main` subcommand: it needs disk IO, so it cannot be a wasm face. The agent-visible `mbti` face scans the embedded snapshot instead |
| `cmd/jsoncli` | — | JSON bridge for both agent plugins — the DeepSeek Harness one (`riantr/dsh-plugin-pyroduct`) and the MiniMax Code one (`plugin/`) (js target: `moon build --target js` → `_build/js/debug/build/cmd/jsoncli/jsoncli.js`): one JSON request arg `{ "kind": ... }` → one-line JSON reply `{ok, kind, rendered, faces}`. Kinds mirror the model-facing subcommands (31 faces, listed in the bridge's `faces()`); viz composites and `all` stay CLI-only. The bridge is a pure spawner/formatter — all model semantics stay in the renderers it calls |
| `tools/pdfdump` | — | read-only survey records of the source PDF |
| `tools/ifacescan` | — | **`.mbti` 漂移绊线（native 专属）**：走盘读回每个真实的 `pkg.generated.mbti`，逐行（剥 `\r`，与库的 `normalize` 同一口径）比对 `audit::iface_snapshot()` 的内嵌快照。快照过期就变红——这是内嵌快照能成立的全部理由。顺带是接口面唯一的「真读盘」实扫。marked 模型整理 |
| `plugin/` | — | **not a MoonBit package** — the MiniMax Code local plugin (`.minimax-plugin/plugin.json` + `server.mjs` MCP server + the `pyroduct-model` skill + `tools/`). This tree is the source of truth; the installed copy lives in the Desktop data dir (`~/.minimax/plugins/pyroduct-model/`, `.mavis` is a junction to it) and is what the runtime loads. `vendor/jsoncli.js` is a build artifact, gitignored and regenerated |
| `examples/*` | — | one runnable example per package: `plr`, `irm`, `cross_check`, `consumer`, `sediment` (native) |

Each package directory contains a `moon.pkg` whose first lines are a comment explaining the
package's purpose — those comments are package-level docs, keep them accurate.

## Dependency rule (enforced by convention; keep it)

- Outside the four exceptions below, packages may only use official `moonbitlang/*`
  (mostly `moonbitlang/core`); no third-party libraries.
- `moonbitlang/async@0.22.11` — consumers `cmd/coord` (native disk I/O, the
  coordinator checkpoint) and `tools/ifacescan` + `cmd/ifacescan` (the `.mbti`
  drift tripwire and its CLI; also native disk I/O).
- `riantr/moonbit_doubleML@0.164.71` — consumers `dmlref` (cross-check of our
  from-scratch estimator) and `causal` (0.163.3-deep diagnostics: sensitivity,
  multiple-testing correction, BLP heterogeneity — read-only, no gate).
- `riantr/snn_mbt@0.166.2` (pulls `riantr/moonbit_image@0.3.9`) — sole consumer `snnref`
  (spike-sediment experiment, cross-check only). `snn_mbt` declares native as its only
  target, so `snnref` and `examples/sediment` are `+native`: the wasm gate skips them,
  run `moon test --target native snnref` separately.
- `riantr/moonbit_static_analysis@0.6.1` — sole consumer `audit` (three-lens
  static audit of the subject machine: the library's moon.mod names pyroduct
  its reference consumer; `src` stays zero-import — `audit` converts the real
  tables into a plain-data `MachineSpec` above it).
- `ml`'s DoubleML is fully self-contained: never import a numerics library into `ml`.
- First-party imports stay minimal and point downward only (`evolution` imports `src` as
  `@sm` for the cycle). `src/moon.pkg` has **zero imports** — never add an environment,
  RNG, or numerics dependency to `src`; producers of slot content live above it.

## Code conventions

- **Language**: code identifiers, type names and doc comments are Chinese + English mixed;
  doc comments (`///`) explaining provenance are typically Chinese. Follow the surrounding
  file.
- **MoonBit style**: `///|` marker before each top-level definition; `pub`/`pub(all)` for
  the exported surface; explicit `extend T with Eq::{equal, not_equal}` instead of relying
  on implicit Eq promotion; `derive(Eq, Debug)` on data enums/structs.
- **Data-as-code**: models are literal data tables (states, transitions, phases) with a
  source citation attached to every construct — `gloss` holds the text's own wording
  verbatim. There is no page-number field: `P.xx` appears only where the pdfdump survey
  really recorded one (`multi`/`group`/`society`, plus three spots in `evolution`), never in
  `src`. Do not claim a page ref the table does not carry. Distinguish 原文直述 (direct from
  the text) from 模型整理 (model reconstruction) when adding constructs.
- **Naming discipline**: state and phase names are exactly two characters (designations in
  `general.mbt`); keep new names in that register and structural only. Drive slots
  (`src::Slot`) follow the same rule.
- **Drive-slot discipline**: new `Trigger`s must be placed by `Trigger::slot` (exhaustive
  match — the compiler enforces it); 共在 (`CoBeing`) is never merged into 处境/行动
  (the other is not part of the environment); 先行 (`Antecedent`) carries no numbers —
  probabilities live in `ml`/`evolution`. `src::step` returns only 迁/守/未定/同归/无路;
  `未定` is resolved by the genome (双诚之比) in `evolution`, never inside `src`, and
  `Block` outcomes must never be papered over into a fabricated move. The same
  discipline holds in `group`/`society`, which have no drive slots at all: their
  `step(state, trigger)` takes 迁/守/未定/无路 and **no** `同归` (the shape needs
  slots), plus `Open` for one-trigger-two-destinations. group has exactly one such
  pair and it is flagged in the report as a **data question** — never resolve it
  inside the machine.
- **Tests are black-box**: test files (e.g. `*_test.mbt`) exercise only the package's public
  API via `@pkg.…` and lock invariants — e.g. `no_final_closure()` (no terminal state, gap
  always reachable), residue always positive, constitutional clauses, `decision_ok()`.
  When you change a model, extend the invariant tests, not just snapshots.
- **Determinism**: all randomness goes through fixed seeds (`ml`'s splitmix64 `Rng`,
  evolution round seeds, external `seed=3141`). Never introduce unseeded randomness.
- **Report symmetry**: each layer has a `report`-style renderer (`render_report` /
  `report.mbt`); new user-facing constructs should appear there and in the matching
  `cmd/main` subcommand.

## When you change a model

1. Update the data tables and any rendered reports together.
2. Keep counts consistent: state/transition/phase totals appear in tests, README tables,
   and `moon.mod` description — update all of them. `README.mbt.md` (English) and
   `README.zh.mbt.md` (Chinese) follow the `moonbit-community/rabbita` README style
   and deliberately present only the
   state-machine family (`src`/`multi`/`group`/`society`), the agent layer (`evolution`)
   and the coordinator — `ml`, `dmlref` and `examples` are not presented there.
3. Run the full gate (`moon check` + `moon test` + `moon fmt --check`) and, for
   coordinator/evolution changes, `moon run --target native cmd/coord` to confirm the
   checkpoint round-trips (`往返一致 true`).
