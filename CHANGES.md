### [2026-12-01]
#### Version:
#####   Package:
#####    pixiu: 0.191.1
#####
#### **Descriptions：**
    1.Packaging and release:
        1) Include the offline report viewer, templates, themes, and language files in release builds
        2) Add GitHub Actions publishing via PyPI Trusted Publishing for formal releases, with checks for matching tags, valid artifacts, and required report resources
    2.Samples and documentation:
        1) Replace unverified quote samples with a reproducible, offline-generated USDCHF minute fixture
        2) Keep the sample backtests and UTC fixture coverage, and use strategy-neutral runtime-state examples in both Scenario documents
    3.Validation:
        1) Run the full regression suite and validate the wheel and source archive against the release workflow

### [2026-11-30]
#### Version:
#####   Package:
#####    pixiu: 0.191.0
#####
#### **Descriptions：**
    1.Offline backtest report:
        1) Export standalone offline HTML by default for normal CLI backtests under pxdata/reports/<run_id>/; print paths without opening the browser
        2) Package review and compact templates and layout presets; seed only the editable starter-review example in the user template directory
        3) Add offline layout switching and JSON imports without changing the HTML shell or resetting the chart window and selected order
        4) Capture executed price bars, valued account snapshots, fills, partial-close lineage and settlement separately from live chart sampling; leave unverified costs unavailable
        5) Keep legacy EA APIs, live chart messages and the Python chart replay API unchanged; verify serial and multiprocessing result parity
        6) Keep offline export off for --fast and optimizer candidates by default; support --chart-report PATH and --no-chart-report
        7) Stream lossless column data to reduce report size and memory without dropping trades, account snapshots or drawdown
        8) Add five offline chart themes and local JSON theme/layout imports without changing chart data
        9) Default to Graphite and English; add configurable report languages, per-panel hover values and saved display preferences
        10) Save browser-wide display defaults for first-time reports while giving report-specific settings priority
        11) Pin the price chart and allow other panels to be hidden, restored, and reordered by pointer or keyboard
    2.Validation:
        1) Tester and offline report suites pass: 146 tests and 76 subtests; verify chart tooltips, language switching and preference restoration in Chrome
        2) Verify local HTML drawing, order selection and layout switching in Chrome after moving the template directory
        3) Verify that a separate offline report inherits saved defaults and that report-specific preferences take priority
        4) Verify both distribution archives include report templates, palettes and language files, and that the wheel loads the assets outside the repository
        5) Compare 30- and 90-day chart demo runs and an 11,278-fill stress sample; preserve execution, equity, drawdown and native metric data across encodings

### [2026-11-24]
#### **Descriptions：**
    1.Publication hygiene:
        1) Remove private strategy/project names, external implementation-log references and internal tracking identifiers from release notes and performance documentation
        2) Replace machine-specific benchmark result paths with generic examples while preserving engine test results and performance limitations
        3) Ignore local runtime state, profiler output, environment credentials and private key files without deleting local data or changing engine behavior
        4) Keep Git history unchanged; historical personal paths require a separately approved history-cleanup procedure
    2.Validation:
        1) Rescan 120 publishable text files for identified private names/paths and high-confidence credential patterns; no matches remain for those checks
        2) Verify 19 sensitive-file ignore cases and 12 public/template exceptions; preserve all 35 local runtime files outside the submission candidate list
        3) Initialization and UTC fixture tests pass: 18 passed, 5 subtests passed; document links and whitespace checks pass

### [2026-11-22]
#### Version:
#####   Package:
#####    pixiu: 0.190.0.20261122
#####
#### **Descriptions：**
    1.Frozen dependencies:
        1) Accept optional preauthorized script_libs for settings initialization and parsing; validate runtime requirements before execution and load code with its compile identity before EA hooks
        2) Use the same frozen libraries for Tester preview, effective-settings validation and native execution without filesystem lookup or source concatenation
        3) Preserve explicit library/hook failures, temporary context restoration and existing financial/execution logic
    2.Tests:
        1) Add five initialization regressions for late parameter registration, compile identities, no filesystem resolution, compatibility rejection and final override validation
        2) Full local engine verification: 117 tests and 76 subtests pass
        3) Local verification only; no package publishing, production, database or broker operations

### [2026-11-20]
#### **Descriptions：**
    1.Tests / UTC fixture:
        1) Derive the reference CSV test window from its first/last epoch with explicit UTC offsets instead of parsing host-local date-only strings
        2) Preserve every original CSV row, indicator/order/scenario/financial assertion and engine runtime byte; add two boundary/row-selection regressions
        3) Isolated Python3.13.18/RestrictedPython8.4 verification retains the original109/14-failure UTC result, then passes all109 after the two-line fixture fix in UTC/Asia-Shanghai/America-New_York
    2.Scope:
        1) Test-only correction; package version and fixed engine wheel unchanged, no publish/production/database/broker/Git operations

### [2026-11-16]
#### Version:
#####   Package:
#####    pixiu: 0.189.0.20261116
#####
#### **Descriptions：**
    1.Initialization errors:
        1) Propagate declared initialization/validation hook exceptions as EAInitializationError with hook/script identity and original cause; restore temporary context in finally
        2) Stop swallowing compilation, metadata/settings parsing and final effective-settings validation errors; constructor failures cannot later become native success
        3) Preserve optional hooks for engine-only scripts and separately logged speculative preview failures without real market/account context; no zero-argument hook compatibility fallback
    2.Tests:
        1) Add 11 initialization regressions for shared loaders, context restoration, constructor/final settings and loaded-library hooks
        2) Correct the old base test script to accept the actual settings argument instead of depending on swallowed TypeError/validation errors
        3) Full 109 engine tests pass with optional test dependencies installed
    3.Release:
        1) Version and local wheel prepared only; no package upload, production deployment, broker/database operations or Git commit/push

### [2026-11-15]
#### Version:
#####   Package:
#####    pixiu: 0.188.*.20261115
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Initialize report.balance from the actual initial account instead of zero
        2) Synchronize report.balance with existing account sampling, including final liquidation and early-stop finalization; zero-trade and breakeven runs no longer retain a zero or stale balance
        3) Preserve account cash, order execution, profit/trade counters, drawdown sampling, return formulas, failure statuses and export schemas; do not infer profits from balance changes or recalculate trading statistics
    2.tests:
        1) Reproduce zero-trade, initialization, account-sample, scenario override and breakeven report failures before the fix
        2) Cover normal/Fast execution, early stop, valid zero/negative balances, final callbacks and successful/failed liquidation without external services
        3) Full engine suite: 99 tests and 71 subtests pass; correct the existing return-ratio fixture to explicitly set its intended settled endpoint instead of relying on the old invalid zero report value
        4) Verification does not access production, databases, Redis, upstream APIs or brokers

### [2026-11-13]
#### **Descriptions：**
    1.docs / README:
        1) Add the standalone pixiu-ai-analysis-v1 design draft for local/server analysis scheduling, structured features, optional EA subscription, and legacy compatibility
        2) Define point-in-time input snapshots, generation/publication delays, expiry and revocation, consumer view watermarks, model-knowledge leakage limits, and archived versus reconstructed history
        3) Specify immutable archives, notification boundaries, shared strict execution auditing, evidence-linked manual plans, privacy, and phased acceptance requirements
        4) Keep AI data separate from control permissions; cross-link the manual intervention and market event protocols without adding runtime functionality or changing the package version
        5) Extend the AI draft with proposed RequestAIAnalysis/GetAIAnalysisRequest APIs, asynchronous requester-only results, durable idempotency, context permissions, deadlines, frozen consumer views, and exact request replay/audit requirements
    2.Validation:
        1) Strictly parse all 9 AI and 8 control JSON examples; check identifiers, feature contracts/ranges, UTC chronology, TTL, evidence and consumer-view references
        2) Verify 22 local document links and generic AI examples; confirm existing MarketEventStore payload preservation/publication filtering and its documented lack of AI expiry enforcement
        3) Documentation-only validation; no runtime functionality is added and the full application test suite is not rerun
        4) Recheck request/job/result links, context bounds, submission-to-deadline chronology, publication/consumer ordering, requester-only policy, and completed-but-expired response examples

### [2026-11-12]
#### Version:
#####   Package:
#####    pixiu: 0.187.*.20261112
#####
#### **Descriptions：**
    1.ea_base.py / base package:
        1) Add optional requires_pixiu source-header metadata without changing legacy EA settings or library declarations
        2) Validate PEP 440 version constraints before EA initialization, and reject invalid, duplicate, empty, incompatible, or unverifiable requirements with EACompatibilityError
        3) Check source requirements for loaded and injected script libraries before execution, without adding checks to normal per-tick execution
        4) Keep prerelease admission explicit and preserve undeclared legacy EA behavior even when the runtime version is unknown
    2.ea_tester.py / setup.py:
        1) Preserve compatibility-error propagation through settings initialization and declare packaging>=20.0 as a runtime dependency
    3.test_pixiu.py:
        1) Cover metadata parsing, version ranges, unknown versions, prereleases, local versions, pre-execution rejection, library checks, legacy execution, and unchanged settings
        2) Verify that compiled scripts do not repeat version validation on subsequent ticks
    4.README / docs:
        1) Add English and Chinese EA runtime requirement documentation, examples, error handling, and older-runtime compatibility boundaries
        2) Add a standalone pixiu-control-v1 manual intervention design draft for local/server controls, guarded takeover, command deduplication, immutable plans, optional EA hooks, and deterministic replay
        3) Document a generic hedged-position walkthrough, transient exposure and partial-fill failure handling, old-EA recovery limits, security requirements, and phased implementation acceptance tests; no runtime implementation is added by this draft
        4) Extend the manual intervention draft with optional EA command_specs/UI declarations, shared forms, read-only proposal phases, definition versioning, and legacy fallback without adding EA callbacks
        5) Specify legacy/strict audit profiles, trusted origin and requester/decision/executor attribution, durable evidence, retention/integrity policies, and audit/replay coverage without treating Explain as the authoritative ledger
    5.Validation:
        1) Full test_pixiu.py suite passes: 94 passed, 60 subtests passed, with 7 existing warnings
        2) Focused runtime requirement tests pass: 7 passed, 34 subtests passed; Python compilation and git diff whitespace checks pass
        3) Manual intervention draft JSON examples, local document links, and fixed-quote hedge accounting examples are checked independently; this documentation-only addition does not add runtime functionality
        4) Recheck declarative UI references, normalized parameters, audit role/plan links, and all 8 protocol JSON examples; this UI/audit extension remains documentation-only

### [2026-11-11]
#### Version:
#####   Package:
#####    pixiu: 0.186.*.20261111
#####
#### **Descriptions：**
    1.higher_timeframe.py / tester_api_v1.py / symbol.py:
        1) Incrementally aggregate arrived records for static primary-symbol higher timeframes instead of scanning the full M1 prefix on each refresh
        2) Reuse per-version snapshots and indicator computations across fresh and retained market objects
        3) Handle cursor jumps, rewinds and run resets while keeping scenario and foreign-symbol reads on the conservative path
        4) Keep bounded run-local caches and structural counters without changing size, trading or account calculation semantics
        5) Reuse bounded per-version primary-symbol scalar indexes and read price/time scalars after a single refresh without public timestamp copies
        6) Preserve missing-bucket, cursor, source replacement, scenario, foreign-feed and non-tester callback behavior
    2.tests / benchmarks / docs:
        1) Add prefix/reference, rollover, sequence, weekend, invalidation and financial-event parity coverage
        2) Add sequential external-workload measurements with source hashes, full logs and reference-event comparison
        3) Add independent account-equity and drawdown audit tooling and document the first-batch scope
        4) Add scalar-path reference, invalidation, boundary, isolation, cache-limit and normal/Fast financial-event regressions
        5) Document post-scalar profiling, anonymous state-access metrics, real-sample codec/copy costs and safe opt-in follow-up proposals without changing EA or engine execution
    3.Validation:
        1) Full test_pixiu.py suite passes: 73 passed, 12 subtests passed, with 7 existing warnings
        2) Three sequential 90,784-record full-log runs take 2944.38 / 2995.13 / 2898.79 seconds; median 2944.38 seconds versus the existing correct-baseline log at 4315.94 seconds
        3) All 902 order events, 90,785 account events and 38 printed report rows match the correct baseline in every run
        4) Independent account identities, final settlement and equity drawdown audits pass; no account/DD sampling is removed
        5) Record the first-stage 50-minute result and its original 40-minute follow-up target
        6) Scalar-path follow-up full suite passes: 79 passed, 12 subtests passed, with 7 existing warnings
        7) Scalar-path full runs take 2049.16 / 2048.42 / 2099.49 seconds; median 2049.16 seconds, down 30.40% from the previous 2944.38-second median, with all three below 40 minutes
        8) Preserve exact full reports, all order/account events, independent account identities and DD; keep complete input sampling and file logs
        9) Document the approved no-parallel-backtest measurement policy, recorded desktop/system CPU load, and unchanged timing/logs for the reused first full run
        10) Post-scalar diagnostic replay preserves full reports and every order/account event; independent DD audit and the 79-test suite pass, while profiled/contended timing is excluded from speed acceptance
    4.data_projection.py / LoadData / API docs:
        1) Add opt-in LoadData(..., path=None) projections while preserving legacy full-read decoding, exceptions and three-argument backend forwarding
        2) Reuse bounded per-tester JSON5 decode trees only after checking current storage namespace and immutable raw version; return independent copies of selected subtrees
        3) Invalidate on successful writes, deletes, shared/external replacements and run initialization without concealing malformed data or changing failed-save behavior
        4) Document strict path errors, unchanged scope rules, cache limits and opt-in performance tradeoffs in both API references
        5) Add path, sandbox, cache invalidation, scope isolation, copy independence, scenario-phase visibility and normal/Fast financial-event parity regressions
        6) Full test_pixiu.py suite passes: 87 passed, 26 subtests passed, with 7 existing warnings; account identities, full tick sampling and independently recomputed DD pass in all six comparison modes
        7) Add a reproducible synthetic LoadData diagnostic with alternating three-run CPU/wall medians, recorded host load, full replay logs and independent financial audits
        8) Measure 7.27x local small-subtree speedup at 97.5% reuse and 5.78x in the state-heavy write-every-five-ticks replay; document cold-version/whole-root slowdowns and keep these results separate from private-EA full-run acceptance

### [2026-11-10]
#### Version:
#####   Package:
#####    pixiu: 0.185.*.20261110
#####
#### **Descriptions：**
    1.tester_api_v1.py / symbol.py / pxtester.py:
        1) Reuse bounded run-local SMA/ATR computation caches for immutable base-timeframe inputs
        2) Limit EA-visible arrays to processed history and aggregate forming higher-timeframe bars without future sub-bars
        3) Preserve retained market/indicator object refresh, reject negative shifts, and prevent insufficient-history index wraparound
        4) Replace linear timestamp lookup with bounded binary search and reset caches between runs
    2.ea_tester.py:
        1) Reuse non-FX account valuations only after conservative quote, position, account and policy content checks
        2) Keep dynamic FX on full revaluation and synchronize base-timeframe account history on valuation reads
        3) Vectorize return calculations without changing sample selection or nonpositive-equity handling
    3.tests / benchmarks / docs:
        1) Add future-tail, prefix, same-timestamp, forming-bar, scenario mutation, retained-view, account-cache and return-ratio regressions
        2) Update the higher-timeframe test oracle to use only arrived observations
        3) Validate unchanged public benchmark financial fingerprints and document measured speedups and remaining scope

### [2026-11-09]
#### Version:
#####   Package:
#####    pixiu: 0.184.*.20261109
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Revalue remaining positions before account logging and drawdown updates to prevent double-counting realized losses as floating losses
        2) Refresh equity, margin, free margin, and margin level after EA trades and before margin checks
        3) Calculate realized P/L from the actual close fill and book it at account currency precision
        4) Preserve residual position margin, tags, commission, and swap fields during partial closes without charging opening commission again
        5) Follow residual UIDs during close-all, check close errors, and stop explicitly on no progress or the retry safety limit
        6) Liquidate at executable Bid/Ask quotes on the last executed tick, and expose failures with remaining positions instead of silently succeeding
    2.pxtester.py:
        1) Include errid, errmsg, and liquidation diagnostics in serialized results while preserving the report field
        2) Display final liquidation failures in terminal and live report messages
    3.test_pixiu.py:
        1) Cover hedge close ordering, batch closes, same-tick fills, partial-close UID continuation, cost-field preservation, SL/TP, and dynamic currency conversion
        2) Cover failed or non-progressing liquidation, result serialization, and max_tick settlement without future prices
        3) Drive drawdown tests with actual seeded positions and price paths instead of manually injecting cached floating P/L
    4.docs/report-drawdown.zh.md:
        1) Document account valuation, liquidation diagnostics, and the scope of existing commission and swap handling

### [2026-10-26]
#### Version:
#####   Package:
#####    pixiu: 0.183.*.20261026
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Fix Max Drawdown to track every completed tick's equity valuation, including floating profit/loss and final settlement
        2) Remove the initial-balance restriction and stale equity updates from the trade report path
        3) Use an O(1) running equity peak and preserve existing negative amount/rate report fields for the same peak/trough pair
        4) Keep peak/trough times and equity values in temporary diagnostic state
    2.test_pixiu.py:
        1) Cover drawdowns above initial balance, open-position losses, final-tick lows, new peaks, unchanged equity, and paired amount/rate behavior
        2) Compare report values against independent account-log recalculation with graph collection enabled and disabled
    3.docs/report-drawdown.zh.md:
        1) Document Equity Max Drawdown semantics, calculation, diagnostic fields, and historical report migration

### [2026-08-12]
#### Version:
#####   Package:
#####    pixiu: 0.182.*.20260812
#####
#### **Descriptions：**
    1.docs/market-events-protocol.zh.md:
        1) Add standalone third-party market event protocol for news, calendar events, market messages, exchange notices, holidays, corporate actions, and macro releases
        2) Define MarketEvent, event_time, available_time, source_snapshot_time, and instrument_id models
        3) Document deterministic backtest replay, no-future visibility rules, price alignment, cache layout, replay package fields, and security guidance
        4) Include future extension notes for stocks, bonds, futures, options, crypto, funds, and multi-asset portfolios
    2.pixiu/events/market_events.py:
        1) Add reusable MarketEventStore outside tester
        2) Support normalized event loading from JSON, JSONL, and CSV files
        3) Add query, upcoming, and latest event filters by instrument, symbol, venue, asset class, event type, impact, time range, and visible fields
        4) Build replay-safe event payloads and source manifests for chart/report export
        5) Redact sensitive provider fields before events are exposed to EA scripts or replay packages
    3.api.py / tester_api_v1.py / ea_tester.py / ea_tester_context.py:
        1) Add GetMarketEvents, GetUpcomingMarketEvents, and GetLatestMarketEvents API declarations and tester forwarding
        2) Initialize market event stores from tester config and attach replay market events to chart replay metadata
        3) Add optional on-demand EA Explain Chart support through PX_GetEAExplainChartTypes and PX_GetEAExplainChart exported EA functions
        4) Normalize unsupported, invalid, oversized, and failed Explain Chart responses without interrupting normal EA execution
    4.docs/ea-explain-protocol.zh.md:
        1) Extend the open-source EA Explain protocol with optional on-demand Explain Chart capability
        2) Define chart type discovery, chart request/response schemas, failure responses, limits, and compatibility behavior for EAs that do not support charts
        3) Add Pixiu-native chart payload fields with TradingView-compatible drawing terminology for lines, markers, rectangles, text, and price/time annotations
    5.pixiu/chart package:
        1) Move chart protocol, browser viewer, and live chart server into the reusable pixiu.chart package
        2) Add PixiuChartLiveServer as the neutral live chart server name while keeping EATesterGraphServer as a compatibility alias
        3) Remove old tester wrapper modules for moved chart/event code and keep pixiu.tester package-level re-exports for common imports
        4) Add render_ea_explain_chart_png for standalone on-demand Explain Chart image rendering
    6.docs/chart-protocol.md / docs/chart-protocol.zh.md:
        1) Update public chart protocol documentation to reference pixiu.chart renderer APIs
        2) Document PixiuChartLiveServer as the shared live chart server entry point
    7.samples:
        1) Add chart_demo config, EA script, runner, and usage notes for browser chart replay and on-demand Explain Chart PNG generation
        2) Use cross-platform temporary output paths and avoid local machine-specific paths in release samples
    8.test_pixiu.py / tests/scripts:
        1) Add regression coverage for market event visibility, instrument filtering, and chart replay event export
        2) Add regression coverage for on-demand Explain Chart discovery, chart payload retrieval, unsupported EA behavior, and standalone PNG rendering
        3) Update chart/live server tests to import shared APIs from pixiu.chart while preserving pixiu.tester package-level compatibility imports
        4) Replace fake secret-looking test strings with neutral redaction sentinels to reduce release scanner false positives
    9..gitignore:
        1) Ignore local pxcache, samples/pxcache, build outputs, private files, Python bytecode, and common backup artifacts
    10.setup.py:
        1) Bump package version to 0.182.0
    11.Validation:
        1) Full test_pixiu.py suite passes: 46 passed
        2) Focused chart/live/explain/market-events regression tests pass
        3) Temporary sdist and wheel build succeeds
        4) Release artifact scan finds no local paths, private account cache filenames, pxcache data, secret-looking test strings, private key files, or environment files

### [2026-08-09]
#### Version:
#####   Package:
#####    pixiu: 0.181.*.20260809
#####
#### **Descriptions：**
    1.main.py / pxtester.py / ea_tester.py:
        1) Add --fast tester profile for local smoke tests
        2) Disable Explain collection by default in --fast mode, with --explain on/off/auto override
        3) Skip heavy graph tick collection and chart replay generation in --fast mode unless chart output is requested
        4) Add --max-tick CLI override for quick bounded test runs
    2.README.md:
        1) Document --fast, --explain, --max-tick, --graph, and --chart-report tester options
    3.README.zh.md / SCENARIO.md / SCENARIO.zh.md / samples:
        1) Replace project-specific example strategy names and paths with generic sample terminology
    4.test_pixiu.py:
        1) Add regression coverage for disabled Explain collection
        2) Add regression coverage for fast runtime option defaults and --explain on override
    5.setup.py:
        1) Bump package version to 0.181.0
    6.Validation:
        1) Full test_pixiu.py suite passes: 40 passed
        2) Sample fast-vs-normal report comparison keeps core report values identical
        3) setup.py --version reports 0.181.0 and strict metadata check passes
        4) Temporary sdist/wheel build succeeds and release artifacts do not include cache, backup, local path, or private key files

### [2026-08-04]
#### Version:
#####   Package:
#####    pixiu: 0.180.*.20260804
#####
#### **Descriptions：**
    1.docs/ea-explain-protocol.zh.md:
        1) Add Pixiu EA Explain protocol design for the open-source standalone project
        2) Define the two EA-facing Explain APIs: PX_UpdateEAExplainStatus and PX_AppendEAExplainEvent
        3) Define status, event, and materialized order_state data models
        4) Define object/list input validation, context normalization, payload limits, and chart protocol mapping
        5) Keep the protocol independent from external runtimes and specific EA implementations
    2.api.py / tester_api_v1.py:
        1) Add PX_UpdateEAExplainStatus API declaration and tester forwarding
        2) Add PX_AppendEAExplainEvent API declaration and tester forwarding
        3) Allow PX_AppendEAExplainEvent to accept one event object or a list of event objects
    3.ea_tester.py / ea_tester_context.py:
        1) Add tester-side EA Explain status, event, order_state, and warning buffers
        2) Normalize Explain payloads with schema, type, run mode, run id, symbol, script metadata, and UTC tick time
        3) Validate Explain input object shapes and skip invalid batch items without interrupting the tester
        4) Enforce per-event and batch limits for low-overhead Explain collection
        5) Materialize order_state from event order_state payloads
        6) Add build_ea_explain_export and save_ea_explain_files for explain_status.json, explain_events.jsonl, and explain_orders.json
    4.chart_protocol.py:
        1) Map normalized Explain events into Pixiu chart protocol events
        2) Preserve original Explain payloads for future viewer tooltips and timeline display
    5.test_pixiu.py:
        1) Add regression coverage for Explain event mapping in LegacyChartAdapter
        2) Add regression coverage for tester Explain API injection, status/event normalization, batch events, invalid event handling, order_state materialization, chart replay, and JSON/JSONL export
    6.setup.py:
        1) Bump package version to 0.180.0
    7.Validation:
        1) Full test_pixiu.py suite passes: 38 passed
    8.docs/ops-api:
        1) Replace project-specific wording with runtime-neutral terminology for public release
        2) Remove concrete external project identifiers from the Ops API resource model

### [2026-06-20]
#### Version:
#####   Package:
#####    pixiu: 0.179.*.20260620
#####
#### **Descriptions：**
    1.pxtester.py:
        1) Fix chart replay frame timestamps to use the raw feed epoch from current_time()
        2) Avoid converting Time() naive UTC datetimes with timestamp(), which shifts graph frames in local time zones such as Asia/Shanghai
        3) Keep generated chart_replay in test_graph_data for downstream browser/report validation
        4) Send final report data to the live chart server when tester graph mode is enabled
        5) Add throttled live report updates during tester execution to avoid per-tick report serialization overhead
        6) Attach throttled live report snapshots to update_data messages so the browser report panel can refresh during fast backtests
        7) Serialize live graph messages as strict JSON and convert NaN/Infinity report values to null
        8) Attach sanitized test configuration and final EA script settings metadata to the first live chart update
    2.chart protocol / chart viewer:
        1) Verify the time-fixed chart protocol report fixture with anonymized sample replay data
        2) Confirm order markers and graph frames now use the same UTC time base
        3) Confirm #36 CLOSE at 2026-05-11 18:25:00 UTC matches the same-minute frame range
        4) Confirm #37 OPEN at 2026-05-11 20:20:00 UTC is within spread tolerance against the same-minute frame
        5) Record remaining small price mismatches as bid/ask or stop-loss execution display semantics, not graph timestamp drift
        6) Add live chart mode using the same browser chart protocol and EventSource updates
        7) Support snapshot replacement and append-only live deltas for frames, account points, orders, logs, and reports
        8) Sanitize embedded chart replay JSON so invalid floating-point values do not break browser parsing
        9) Make report number formatting more consistent with tabular numerals, stable decimals, and percentage formatting
        10) Display report time metrics as UTC time strings and trade/tick count metrics as integers
        11) Make chart time formatting safe for epoch seconds, epoch milliseconds, and date strings
        12) Display browser report metric keys as readable titles such as Sortino Ratio instead of sortino_ratio
        13) Keep preformatted report datetime strings unchanged in the browser to avoid local timezone shifts
        14) Use report desc/type/precision metadata so browser report values follow terminal formatting
        15) Remove the browser report metric grid height cap so report rows can expand without inner scrolling
        16) Improve browser order row spacing and wrap long order text within the highlighted row area
        17) Render negative browser report values in red while preserving terminal-compatible value formatting
        18) Use a professional DIN/Helvetica-style numeric font stack with tabular numerals for browser chart numbers
        19) Add a Settings panel that shows sanitized test configuration and final EA script settings
        20) Redact sensitive chart metadata fields and collapse local file paths to file names before embedding HTML
        21) Populate the Settings panel from live chart metadata as soon as the first live update arrives
        22) Add an Orders panel native details/summary collapse control that matches the Test Config folding style
        23) Lazy-render formatted Settings JSON so large test_config/script_settings payloads do not block the first chart render
        24) Add English chart protocol documentation mirroring docs/chart-protocol.zh.md
    3.test_pixiu.py:
        1) Add regression coverage that PXTester graph ticks preserve the raw epoch timestamp
        2) Verify full test suite passes after the timestamp fix
        3) Add live chart HTML regression coverage
        4) Add live chart state conversion coverage from PXTester update_data messages
        5) Add regression coverage for throttled PXTester live report pushes
        6) Add regression coverage for NaN/Infinity report values in live and browser chart JSON
        7) Add regression coverage for Sharpe/Sortino calculation from the account equity curve
    4.ea_tester_graph.py:
        1) Replace the legacy Dash/Plotly graph server with a lightweight standard-library HTTP server
        2) Serve the new browser live chart at http://127.0.0.1:8050 when tester graph mode is enabled
        3) Add /snapshot JSON endpoint for the current chart protocol state
        4) Add /events Server-Sent Events endpoint for live protocol deltas
        5) Support update_report messages and merge report summary into the live chart protocol snapshot
        6) Merge report summaries carried by update_data messages into the live chart protocol snapshot
        7) Write /snapshot and /events payloads as strict JSON to keep EventSource updates browser-safe
        8) Preserve lightweight report item metadata for terminal-compatible browser formatting
        9) Merge and sanitize metadata carried by update_data messages for live Settings display
    5.main.py:
        1) Change -g/--graph from a boolean flag to a live chart URL such as http://127.0.0.1:8051
        2) Bind the live chart server to the host and port parsed from the graph URL
        3) Automatically open the live chart URL when graph mode is enabled
        4) Keep -g true as a compatibility alias for http://127.0.0.1:8050
        5) Preserve chart replay metadata when replaying saved graph_data into the live chart server
    6.setup.py:
        1) Remove dash and plotly runtime dependencies
        2) Bump package version to 0.179.0
    7.Validation:
        1) Same-minute order/frame match with spread tolerance: 214 / 218
        2) Old minus-8-hour matching behavior after the fix: 1 / 218
        3) Runtime JavaScript syntax check for the generated chart HTML passes
        4) Live chart HTTP server smoke test passes
        5) Live chart report smoke test passes
        6) Live chart realtime report smoke test passes
    8.ea_tester.py:
        1) Calculate Sharpe and Sortino ratios from the full account equity curve when available
        2) Use log returns for the account equity curve
        3) Calculate Sortino with downside deviation from negative excess returns
        4) Clear return_logs during init_data to avoid reusing stale return samples
        5) Anchor Sharpe/Sortino return samples at init_balance so the first account log cannot become the implicit baseline
        6) Anchor Sharpe/Sortino return samples at final realized balance and clear stale floating profit after close_all_orders

### [2026-05-27]
#### Version:
#####   Package:
#####    pixiu: 0.178.*.20260527
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Add dynamic cross-currency conversion helpers for tester profit and margin calculation
        2) Add direct_then_usd conversion path resolution
        3) Prefer direct conversion symbols first, then fall back to USD bridge symbols
        4) Add latest_before_or_at_tick conversion tick lookup
        5) Add CalcProfit/CalcMargin/TickValue/PipValue tester implementations
    2.pxtester.py:
        1) Add per-symbol tick data cache for conversion symbols
        2) Allow channel-backed tick data loading for inferred conversion symbols before backtest execution
    3.api.py / tester_api_v1.py:
        1) Add EA-facing CalcProfit and CalcMargin APIs with MT5-style aliases
        2) Add EA-facing TickValue and PipValue APIs
    4.test_pixiu.py:
        1) Add regression tests for direct cross-currency profit conversion
        2) Add regression tests for direct pair priority
        3) Add regression tests for USD bridge conversion when direct pair is unavailable
        4) Add script-level regression coverage for CalcProfit, CalcMargin, TickValue, and PipValue
    5.README.md / README.zh.md:
        1) Document cross-currency dynamic conversion configuration in the API/config guide
        2) Document CalcProfit, CalcMargin, TickValue, and PipValue
    6.CROSS_CURRENCY.md / CROSS_CURRENCY.zh.md:
        1) Add cross-currency conversion development design and implementation notes

### [2026-05-14]
#### Version:
#####   Package:
#####    pixiu: 0.177.*.20260514
#####
#### **Descriptions：**
    1.ea_base.py:
        1) Add AddParam helper support for desc, optimizable, and optimization metadata
    2.api.py:
        1) Document AddParam optimization metadata fields in the API declaration
    3.README.md / README.zh.md:
        1) Add EA parameter optimization metadata documentation and examples
        2) Recommend config.optimizable=false by default and define config.optimization usage
    4.ts_settings.py / test_pixiu.py:
        1) Add optimization metadata script-setting examples
        2) Add regression coverage for optimizable and optimization metadata parsing

### [2026-05-13]
#### Version:
#####   Package:
#####    pixiu: 0.176.*.20260513
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Keep tester order history robust when open, modify, close, partial close, or seeded orders do not include tags
        2) Default missing order tags to an empty dict to avoid KeyError in diagnostic EA order tests


### [2026-05-07]
#### Version:
#####   Package:
#####    pixiu: 0.175.*.20260507
#####
#### **Descriptions：**
    1.api.py:
        1) Add read-only EASettings accessor class for script parameters
    2.api_base.py:
        1) Inject global EA_SETTINGS into EA safe globals
        2) EA_SETTINGS reads values from the existing GetParam/script_settings.params path
    3.test_pixiu.py:
        1) Add test_ea_tester_ea_settings_accessor
        2) Verify EA_SETTINGS.xxx and EA_SETTINGS.get(name, default, value_type)
    4.README.md / README.zh.md:
        1) Document EA_SETTINGS usage


### [2026-05-06]
#### Version:
#####   Package:
#####    pixiu: 0.174.*.20260506
#####
#### **Descriptions：**
    1.api.py:
        1) Add UpdateOrderTags API declaration
        2) Add SetOrderTags API declaration
    2.tester_api_v1.py:
        1) Add tester API forwarding for UpdateOrderTags and SetOrderTags
    3.ea_tester.py:
        1) Add in-memory order tags update support
        2) Support merge, replace, remove_keys and expected_tag_ver checks
        3) Keep order trading fields unchanged when only tags are updated
    4.ts_order_market.py:
        1) Add API tests for UpdateOrderTags and SetOrderTags


### [2026-04-28]
#### Version:
#####   Package:
#####    pixiu: 0.173.*.20260428
#####
#### **Descriptions：**
    1.api.py:
        1) Add DataScope.ACCOUNT_EA for current account + current EA scope
        2) Replace EA_SETTIGNS usage with EA_SETTINGS
    2.ea_tester.py:
        1) Add ACCOUNT_EA persistent data scope support
    3.ea_tester_context.py:
        1) Support injected persistent_data for shared tester state
    4.test_pixiu.py:
        1) Add test_ea_tester_account_ea_scope
    5.__init__.py:
        1) Add __version__ via importlib.metadata
    6.ea_tester.py:
        1) Replace pkg_resources version lookup with pixiu.__version__
    7.ea_optimizer.py:
        1) Replace pkg_resources version lookup with pixiu.__version__

### [2026-04-24]
#### Version:
#####   Package:
#####    pixiu: 0.172.*.20260424
#####
#### **Descriptions：**
    1.scenario.py:
        1) Add ScenarioEngine
        2) Add initial_state support
        3) Add events support
        4) Add mutate_tick support
        5) Add override_spread support
        6) Add place_order support
        7) Add close_order support
        8) Add cancel_order support
    2.ea_tester.py:
        1) Add scenario_engine
        2) Add seed_order
        3) execute_: Add scenario initial_state support
        4) execute_: Add pre_tick, post_order_processing, post_tick hooks
    3.__init__.py:
        1) Export scenario
    4.test_pixiu.py:
        1) Add test_ea_tester_scenario_initial_state
        2) Add test_ea_tester_scenario_mutate_tick
        3) Add test_ea_tester_scenario_place_order
        4) Add test_ea_tester_scenario_cancel_order
    5.ts_scenario.py:
        1) Add scenario tests

### [2025-06-04]
#### Version:
#####   Package:
#####    pixiu: 0.171.*.20250604
#####
#### **Descriptions：**
    1.api_base.py:
        1) Add talib, scipy support

### [2025-04-09]
#### Version:
#####   Package:
#####    pixiu: 0.170.*.20250409
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) parse_config: Add argument params
        2) valid_config: Add argument params
        3) generate_optimization_code_file: Add argument params
    2.pxtester.py:
        1) Replace utcfromtimestamp with utc_from_timestamp
    3.account.py:
        1) Replace utcfromtimestamp with utc_from_timestamp
    4.order.py:
        1) Replace utcfromtimestamp with utc_from_timestamp
    5.symbol.py:
        1) Replace utcfromtimestamp with utc_from_timestamp
    6.ea_tester.py:
        1) Replace utcfromtimestamp with utc_from_timestamp
    7.test_pixiu.py:
        1) Replace utcfromtimestamp with utc_from_timestamp

### [2025-04-08]
#### Version:
#####   Package:
#####    pixiu: 0.169.*.20250408
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) Add MAX_VARIABLES
        2) valid_config: Add percent type
        3) parse_config: Add percent type
        4) calculate_optimization_max_task_count: Add percent type
    2.test_pixiu.py:
        1) Add test_ea_optimizer_config

### [2025-03-31]
#### Version:
#####   Package:
#####    pixiu: 0.168.*.20250331
#####
#### **Descriptions：**
    1. symbol.py:
        1) Replace np.NaN with np.nan

### [2025-03-07]
#### Version:
#####   Package:
#####    pixiu: 0.167.*.20250307
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) Add random_choose_variable

### [2025-03-05]
#### Version:
#####   Package:
#####    pixiu: 0.166.*.20250305
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) Add calculate_optimization_max_task_count


### [2025-03-04]
#### Version:
#####   Package:
#####    pixiu: 0.165.*.20250204
#####
#### **Descriptions：**
    1.Add python 3.9 support

### [2025-02-03]
#### Version:
#####   Package:
#####    pixiu: 0.164.*.20250203
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Replace json with pyjson5

### [2025-02-02]
#### Version:
#####   Package:
#####    pixiu: 0.163.*.20250202
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) __update_report__: Remove calculate_return_ratio
        2) Add update_return_ratio

### [2025-02-01]
#### Version:
#####   Package:
#####    pixiu: 0.162.*.20250201
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) parse_config: Add var_precision, var_type

### [2025-01-23]
#### Version:
#####   Package:
#####    pixiu: 0.161.*.20250123
#####
#### **Descriptions：**
    1.pxtester.py:
      1) Fix errors:         
        self.update_log_time = time.time()
        self.last_update_print_log_index = 0
        self.print_logs

### [2024-12-10]
#### Version:
#####   Package:
#####    pixiu: 0.160.*.20241210
#####
#### **Descriptions：**
    1.ea_base.py:
        1) Modifiied init_script_env: temp context

### [2024-12-06]
#### Version:
#####   Package:
#####    pixiu: 0.159.*.20241206
#####
#### **Descriptions：**
    1.ea_base.py:
        1) Add context
    2.ea_tester.py:
        1) Rename:
            tick_test_start_index -> tick_start_index
            current_tick_index -> tick_current_index
            tick_max_count -> tick_max_index
    3.ea_tester_context.py:
        1) Init

### [2024-12-02]
#### Version:
#####   Package:
#####    pixiu: 0.158.*.20241202
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) get_init_data: add orders

### [2024-11-25]
#### Version:
#####   Package:
#####    pixiu: 0.157.*.20241125
#####
#### **Descriptions：**
    1.errors.py
        1) Add EID_EAT_LOAD_LIBS
    2.ea_base.py:
        1) Add copy_globals

### [2024-11-21]
#### Version:
#####   Package:
#####    pixiu: 0.156.*.20241112
#####
#### **Descriptions：**
    1.ea_tester.py
        1) Fix init_report_data error

### [2024-11-12]
#### Version:
#####   Package:
#####    pixiu: 0.155.*.20241112
#####
#### **Descriptions：**
    1.ea_base.py
        1) Modified init_script_env: add temp_ti


### [2024-11-09]
#### Version:
#####   Package:
#####    pixiu: 0.154.*.20241109
#####
#### **Descriptions：**
    1.ea_tester.py
        1) Add get_init_data

### [2024-10-21]
#### Version:
#####   Package:
#####    pixiu: 0.153.*.20241021
#####
#### **Descriptions：**
    1.Replace json5 with pyjson5

### [2024-10-20]
#### Version:
#####   Package:
#####    pixiu: 0.152.*.20241020
#####
#### **Descriptions：**
    1.ea_builder.py:
        1) Add parse_order_config_tp_sl

### [2024-10-11]
#### Version:
#####   Package:
#####    pixiu: 0.151.*.20241011
#####
#### **Descriptions：**
    1.ea_builder.py:
        1) Fix SymbolBuilder.build_code timeframe bug


### [2024-09-26]
#### Version:
#####   Package:
#####    pixiu: 0.150.*.20240926
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Add start_time, end_time in report
    2.ea_builder.py:
        1) Fix SymbolBuilder.build_code timeframe bug

### [2024-09-25]
#### Version:
#####   Package:
#####    pixiu: 0.149.*.20240925
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) Add generate_optimization_parsed_code: fix header comments missing error
        2）Add class ReplaceValue  


### [2024-09-24]
#### Version:
#####   Package:
#####    pixiu: 0.148.*.20240924
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Change set_errid(errid) to set_error(errid, errmsg) 
        2) Change get_errid -> errid to get_error -> errid, errmsg 

### [2024-08-29]
#### Version:
#####   Package:
#####    pixiu: 0.147.*.20240829
#####
#### **Descriptions：**
    1.ea_optimizer.py:
        1) Fix max_tasks type bug

### [2024-06-30]
#### Version:
#####   Package:
#####    pixiu: 0.146.*.20240630
#####
#### **Descriptions：**
  1.module_indicators.json
    1) Add define

### [2024-06-29]
#### Version:
#####   Package:
#####    pixiu: 0.145.*.20240629
#####
#### **Descriptions：**
  1.ea_builder.py:
    1) parse_options_config: Change format

### [2024-06-27]
#### Version:
#####   Package:
#####    pixiu: 0.144.*.20240627
#####
#### **Descriptions：**
  1.ea_builder.py:
    1) parse_options_config: remove default_options

### [2024-06-25]
#### Version:
#####   Package:
#####    pixiu: 0.143.*.20240625
#####
#### **Descriptions：**
  1.ea_builder.py:
    1) Modified load_builder_config: json format

### [2024-06-24]
#### Version:
#####   Package:
#####    pixiu: 0.142.*.20240624
#####
#### **Descriptions：**
   1.ea_builder.py:
     1) Add valid_order_config

### [2024-05-14]
#### Version:
#####   Package:
#####    pixiu: 0.141.*.20240514
#####
#### **Descriptions：**
     1.Modified ea_tester.py:
       1) Add reset_flags
       2) Add get_errid, set_errid
     2.ea_optimizer.py:
       1) Add generator, max_tasks
        
### [2024-05-08]
#### Version:
#####   Package:
#####    pixiu: 0.140.*.20240508
#####
#### **Descriptions：**
     1.Modified api.py:
       1) iTEMA: symbol_data -> price_data
     2.Modified ea_optimizer.py:
       1) Add calculate_optimization_task_count, generate_variable_md5
        

### [2024-05-02]
#### Version:
#####   Package:
#####    pixiu: 0.139.*.20240502
#####
#### **Descriptions：**
     1.Modified ea_optimizer.py:
       1) Add parse_config_file
       2) Add generate_optimization_code

### [2024-04-26]
#### Version:
#####   Package:
#####    pixiu: 0.138.*.20240426
#####
#### **Descriptions：**
     1.Modified ea_builder.py:
       1) Add entry_func_name, exit_func_name support

### [2024-04-25]
#### Version:
#####   Package:
#####    pixiu: 0.137.*.20240425
#####
#### **Descriptions：**
     1.Add tpeac_parser.py
     2.Modified ea_builder.py:
       1) get_value: '.' instead of '/'
       2) generate_condition_elements_code
       3) Add add_functions_config, find_functions_config
     3.Remove strategy_base.json, runner_base.json, ea_strategy_base.j2, ea_runner_base.j2 
       

### [2024-04-23]
#### Version:
#####   Package:
#####    pixiu: 0.136.*.20240423
#####
#### **Descriptions：**
     1.Modified ea_builder.py:
       

### [2024-04-22]
#### Version:
#####   Package:
#####    pixiu: 0.135.*.20240422
#####
#### **Descriptions：**
     1.Modified ea_builder.py:
       1) Add build_code

### [2024-03-11]
#### Version:
#####   Package:
#####    pixiu: 0.134.*.20240311
#####
#### **Descriptions：**
     1.Modify ea_optimizer.py:
       1) Add show_stats

### [2024-03-10]
#### Version:
#####   Package:
#####    pixiu: 0.133.*.20240310
#####
#### **Descriptions：**
     1.Modify ea_optimizer.py:
       1) Add task stats

### [2024-03-09]
#### Version:
#####   Package:
#####    pixiu: 0.132.*.20240309
#####
#### **Descriptions：**
     1.Modify ea_optimizer.py:
      1) Add testing report 
     2.Modify ea_tester.py:
      1) __add_market_order__: min_volume

### [2024-03-08]
#### Version:
#####   Package:
#####    pixiu: 0.131.*.20240308
#####
#### **Descriptions：**
     1.Modify ea_optimizer.py:
       1) optimize


### [2024-03-07]
#### Version:
#####   Package:
#####    pixiu: 0.130.*.20240307
#####
#### **Descriptions：**
     1.Modify pxtester.py:
      1) Add config_path_to_abs_path
     2.Modify ea_optimizer.py:
      1) Modify parse_config, optimize

### [2024-03-06]
#### Version:
#####   Package:
#####    pixiu: 0.129.*.20240306
#####
#### **Descriptions：**
     1.Modify main.py:
       1) Add action optimize

### [2024-03-05]
#### Version:
#####   Package:
#####    pixiu: 0.128.*.20240305
#####
#### **Descriptions：**
     1.Modify build_strategy.json:
       1) Add variables: adx, adx_period, near_peroid, far_peroid for optimization
     

### [2024-03-03]
#### Version:
#####   Package:
#####    pixiu: 0.127.*.20240303
#####
#### **Descriptions：**
     1.Modify ea_builder.py:
       1) Clean codes
     2.Create ea_optimizer.py


### [2024-02-29]
#### Version:
#####   Package:
#####    pixiu: 0.126.*.2024029
#####
#### **Descriptions：**
     1.Modify ea_strategy_base.j2:
       1) Remove GROUP_MAX_ORDERS
     2.Modify ea_strategy_runner.j2
       1) Add DEBUG_PRINT
     3.Modify ea_builder.py:
       1) Add parse_runner_variables_config, parse_options_config

### [2024-02-28]
#### Version:
#####   Package:
#####    pixiu: 0.125.*.2024028
#####
#### **Descriptions：**
     1.Modify ea_strategy_base.j2:
       1) valid_order_config, valid_order_config_tp_sl, calculate_tp_sl_pips, calculate_order_data

### [2024-02-27]
#### Version:
#####   Package:
#####    pixiu: 0.124.*.2024027
#####
#### **Descriptions：**
     1.Modify ea_builder.py:
     2.ea_strategy_runner.j2:
       1) Add money_to_points, money_to_lots

### [2024-02-26]
#### Version:
#####   Package:
#####    pixiu: 0.123.*.2024026
#####
#### **Descriptions：**
     1.Modify ea_builder.py:
       1) Add get_order_config in class EntryBuilder
       2) Add system_variables in build_data


### [2024-02-24]
#### Version:
#####   Package:
#####    pixiu: 0.122.*.2024024
#####
#### **Descriptions：**
     1.Modify ea_builder.py: 
       1) Add @var, @sym, 
       2) Entry.build_code add order_config
     

### [2024-02-20]
#### Version:
#####   Package:
#####    pixiu: 0.121.*.20240220
#####
#### **Descriptions：**
     1.Modify module_indicators.py:
         Add some indicators

### [2024-02-08]
#### Version:
#####   Package:
#####    pixiu: 0.120.*.20240208
#####
#### **Descriptions：**
     1.Modify ea_builder.py: 

### [2024-02-07]
#### Version:
#####   Package:
#####    pixiu: 0.119.*.20240207
#####
#### **Descriptions：**
     1.Modify ea_builder.py: 

### [2024-02-06]
#### Version:
#####   Package:
#####    pixiu: 0.118.*.20240206
#####
#### **Descriptions：**
     1.Modify ea_builder.py: 
       1) Rename ParmeterBuilder to VariableBuilder
     2)Add black format ea code

### [2024-02-05]
#### Version:
#####   Package:
#####    pixiu: 0.117.*.20240205
#####
#### **Descriptions：**
     1.Modify ea_builder.py: 
       1) Add ParameterBuilder
     2.Add strategy_default.json

### [2024-02-02]
#### Version:
#####   Package:
#####    pixiu: 0.116.*.20240202
#####
#### **Descriptions：**
     1.Modify ea_builder.py:

### [2024-02-01]
#### Version:
#####   Package:
#####    pixiu: 0.115.*.20240201
#####
#### **Descriptions：**
     1.Modify ea_builder.py:

### [2024-01-31]
#### Version:
#####   Package:
#####    pixiu: 0.114.*.20240131
#####
#### **Descriptions：**
     1.Modify ea_builder.py:
     2.Add jinja2

### [2024-01-30]
#### Version:
#####   Package:
#####    pixiu: 0.113.*.20240130
#####
#### **Descriptions：**
     1.Modify ea_builder.py:
       1) EntryBuilder, FunctionBuilder

### [2024-01-29]
#### Version:
#####   Package:
#####    pixiu: 0.112.*.20240129
#####
#### **Descriptions：**
     1.Modify ea_builder.py

### [2024-01-26]
#### Version:
#####   Package:
#####    pixiu: 0.111.*.20240126
#####
#### **Descriptions：**
     1.Create ea_builder.py
       

### [2024-01-25]
#### Version:
#####   Package:
#####    pixiu: 0.110.*.20240125
#####
#### **Descriptions：**
     1.Add builder
       

### [2023-12-07]
#### Version:
#####   Package:
#####    pixiu: 0.109.*.20231207
#####
#### **Descriptions：**
     1.ea_taster.py:
       1) __close_order__
         Fix profit calculation error when closing partitioned volumes  
       

### [2023-11-16]
#### Version:
#####   Package:
#####    pixiu: 0.108.*.20231116
#####
#### **Descriptions：**
     1.main.py:
       1) gen_report_row: 
          Add compare_item['value'] checking

### [2023-11-15]
#### Version:
#####   Package:
#####    pixiu: 0.107.*.20231115
#####
#### **Descriptions：**
     1.ea_tester.py:
       1) __close_order__:
          Fix new order open_price error
     2.ts_order_market.py:
       1) Add from_uid, to_uid test

### [2023-11-14]
#### Version:
#####   Package:
#####    pixiu: 0.106.*.20231114
#####
#### **Descriptions：**
     1.ea_tester.py:
       1) Fix order_to_ndarray KeyError: 'magic_number'
       2) __close_order__:
          Change order comment from 'close by #xxx' to 'from #xxx'
          Remove the tags of closed order
       3) __add_market_order__:
          Add comment checking
     2.ts_order_market.py:
       1) Add close partial order test


### [2023-06-23]
#### Version:
#####   Package:
#####    pixiu: 0.105.*.20230623
#####
#### **Descriptions：**
     1.ea_tester.py:
      1)  Add tick_test_start_index in params
      2)  Add test_period in pixiu config file

### [2023-03-13]
#### Version:
#####   Package:
#####    pixiu: 0.104.*.20230313
#####
#### **Descriptions：**
     1.pxtester.py:
      1) Add get_tick_data_from_yfinance, covert_yfinance_data_to_json 

### [2023-02-26]
#### Version:
#####   Package:
#####    pixiu: 0.103.*.20230226
#####
#### **Descriptions：**
     1.main.py:
      1) start_mp, start_sp: results add exception 

### [2023-02-28]
#### Version:
#####   Package:
#####    pixiu: 0.102.*.20230228
#####
#### **Descriptions：**
     1.ea_tester.py:
       1) Remove parse_script, get_script_init_settings
       2) execute_: Add ValidScriptSettings Error
       3) __init__: self.log_file = open(self.log_path, mode='wt')


### [2023-02-22]
#### Version:
#####   Package:
#####    pixiu: 0.101.*.20230222
#####
#### **Descriptions：**
     1.ea_tester.py:
      1) Add script_settings output

### [2023-02-12]
#### Version:
#####   Package:
#####    pixiu: 0.100.*.20230212
#####
#### **Descriptions：**
     1.ea_tester.py:
       1) Fix get_api missing error.

### [2023-01-11]
#### Version:
#####   Package:
#####    pixiu: 0.99.*.20230111
#####
#### **Descriptions：**
     1.ea_tester.py:
       1) Fix self.current_tick_index exception in execute_(self, ticket)

### [2022-12-28]
#### Version:
#####   Package:
#####    pixiu: 0.98.*.20221228
#####
#### **Descriptions：**
     1.Add global API:
      PX_InitScriptSettings, PX_ValidScriptSettings
      Call order:
       PX_InitScriptSettings -> AddChart/AddParam -> PX_ValidScriptSettings
     2.Add ts_settings.py

### [2022-12-19]
#### Version:
#####   Package:
#####    pixiu: 0.97.*.20221219
#####
#### **Descriptions：**
     1.Add global API:
      PX_InitScriptSettings, PX_ValidScriptSettings
      Call order:
       PX_InitScriptSettings -> AddChart/AddParam -> PX_ValidScriptSettings

### [2022-12-07]
#### Version:
#####   Package:
#####    pixiu: 0.96.*.20221207
#####
#### **Descriptions：**
    1.api.py:
      Add AddChart, AddParam

### [2022-12-06]
#### Version:
#####   Package:
#####    pixiu: 0.95.*.20221206
#####
#### **Descriptions：**
    1.api.py:
      Add AddChart, AddParam

### [2022-12-05]
#### Version:
#####   Package:
#####    pixiu: 0.94.*.20221205
#####
#### **Descriptions：**
   1.pxtester.py:
     1) Replace json with json5

### [2022-12-02]
#### Version:
#####   Package:
#####    pixiu: 0.93.*.20221202
#####
#### **Descriptions：**
   1.pxtester.py:
     1) Fix get_data_info tzinfo error

### [2022-11-04]
#### Version:
#####   Package:
#####    pixiu: 0.92.*.20221104
#####
#### **Descriptions：**
    1.api_base.py:
     1) Add _safe_import

### [2022-10-25]
#### Version:
#####   Package:
#####    pixiu: 0.91.*.20221025
#####
#### **Descriptions：**
    1.ea_tester.py:
     1)Add execute_script

### [2022-08-26]
#### Version:
#####   Package:
#####    pixiu: 0.90.*.20220826
#####
#### **Descriptions：**
    1.test_pixiu.py:
     1) test_ea_tester_func_base: datetime.utcfromtimestamp(new_a['t'][idx])
     2) test_ea_tester_func_indicators: datetime.utcfromtimestamp(new_a['t'][idx])
    2.ts_symbol_data.py:
     1) Change 
            assertEqual(df['time'][valid_shift], get_timeframe_value_by_time(timeframe, c_time, "time").timestamp(),
                f'@ {c_time}, {timeframe}')
        to 
            assertEqual(df['time'][valid_shift], get_timeframe_value_by_time(timeframe, c_time, "time").replace(tzinfo=timezone('UTC')).timestamp(),
                f'@ {c_time}, {timeframe}')
    3.setup.py:
     1) Add requires: dash, plotly


### [2022-08-02]
#### Version:
#####   Package:
#####    pixiu: 0.89.*.20220802
#####
#### **Descriptions：**
    1.ea_tester.py:
     1) Fix calculate_return_ratio return value error

### [2022-07-28]
#### Version:
#####   Package:
#####    pixiu: 0.88.*.20220728
#####
#### **Descriptions：**
    1.pxtester.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp
    2.account.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp
    3.order.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp
    4.symbol.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp
    5.ea_tester.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp
    6.test_pixiu.py:
      1) Change datetime.fromtimestamp to datetime.utcfromtimestamp

### [2022-07-18]
#### Version:
#####   Package:
#####    pixiu: 0.87.*.20220718
#####
#### **Descriptions：**
    1. Fix gen_report_row total_value bug

### [2022-06-20]
#### Version:
#####   Package:
#####    pixiu: 0.86.*.20220620
#####
#### **Descriptions：**
    1.Add ea_tester_graph
       support dash + plotly
        

### [2022-05-18]
#### Version:
#####   Package:
#####    pixiu: 0.85.*.20220518
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Fix calculate_returns calculation error


### [2022-04-26]
#### Version:
#####   Package:
#####    pixiu: 0.84.*.20220426
#####
#### **Descriptions：**
    1.tester_api_v1.py:
        1) Fix __get_indicator__ cache_name error

### [2022-04-24]
#### Version:
#####   Package:
#####    pixiu: 0.83.*.20220424
#####
#### **Descriptions：**
    1.symbol.py:
      1) SymbolIndicator, SymbolPrice, SymbolTime, SymbolData add getitem_index
      2) SymbolPrice add:
            <	__lt__(self, other)
            >	__gt__(self, other)
            <=	__le__(self, other)
            >=	__ge__(self, other)
            ==	__eq__(self, other)
            !=	__ne__(self, other)
            +	__add__(self, other)
            –	__sub__(self, other)
            * __mul__(self, other)
            /	__truediv__(self, other)
            //	__floordiv__(self, other)
            %	__mod__(self, other)
            **	__pow__(self, other)

### [2022-04-23]
#### Version:
#####   Package:
#####    pixiu: 0.82.*.20220423
#####
#### **Descriptions：**
    1.symbol.py:
      1) Add to_dataframe
    2.api_base.py:
      1) env_dict add _iter_unpack_sequence_ # [abs(value - level) < ave for _, level in levels]
    3.ea_node_transformer.py:
      1) Add EARestrictingNodeTransformer

### [2022-04-22]
#### Version:
#####   Package:
#####    pixiu: 0.81.*.20220422
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) Change min_volume initial value to None
    2.pxtester.py:
      1)  Fix on_end_execute item['value'] None error
    3.main.py:
      1)  Fix gen_report_row item['value'] None error

### [2022-04-21]
#### Version:
#####   Package:
#####    pixiu: 0.80.*.20220421
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) report add max_volume

### [2022-04-20]
#### Version:
#####   Package:
#####    pixiu: 0.79.*.20220420
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) Fix __valid_order__ pending order error

### [2022-04-18]
#### Version:
#####   Package:
#####    pixiu: 0.78.*.20220418
#####
#### **Descriptions：**
    1.api_base.py:
      1) env_dictAdd property

### [2022-04-07]
#### Version:
#####   Package:
#####    pixiu: 0.77.*.20220407
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Fix calculate_return_ratio error
        2) Add sortino_ratio

### [2022-04-06]
#### Version:
#####   Package:
#####    pixiu: 0.76.*.20220406
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Add percent_str_to_float
        2) Add calculate_sharpe_ratio

### [2022-04-03]
#### Version:
#####   Package:
#####    pixiu: 0.75.*.20220403
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Add margin_so_so, margin_so_call checking

### [2022-04-02]
#### Version:
#####   Package:
#####    pixiu: 0.74.*.20220402
#####
#### **Descriptions：**
    1.ea_tester.py:
       Fix modify_order order_log error

### [2022-03-30]
#### Version:
#####   Package:
#####    pixiu: 0.73.*.20220330
#####
#### **Descriptions：**
    1.ea_tester.py:
        __remove_pending_order__ pop add None
    2.Add set:
      env_dict["set"]


### [2022-03-10]
#### Version:
#####   Package:
#####    pixiu: 0.72.*.20220310
#####
#### **Descriptions：**
    1.ts_order_buylimit.py,ts_order_buystop.py,ts_order_selllimit.py,ts_order_sellstop.py:
      Add check order.status
    2.api.py:
      Add GetSettings

### [2022-03-09]
#### Version:
#####   Package:
#####    pixiu: 0.71.*.20220309
#####
#### **Descriptions：**
    1.defines.py:
      Add OrderStatus
    2.order.py:
      Add status

### [2022-03-05]
#### Version:
#####   Package:
#####    pixiu: 0.70.*.20220305
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) __process_order__: Add parameters: ask, last_ask, bid, last_bid
      2) __calculate_profit__: Update calculation m
      3) __valid_order__: Add parameters: ask, bid

### [2022-03-04]
#### Version:
#####   Package:
#####    pixiu: 0.69.*.20220304
#####
#### **Descriptions：**
    1.Add PositionType
    2.Fix __valid_order__ pending order error
    3.Fix __close_order__ close_time error

### [2022-03-02]
#### Version:
#####   Package:
#####    pixiu: 0.68.*.20220301
#####
#### **Descriptions：**
    1.ea_tester.py: Add volume_precision

### [2022-03-01]
#### Version:
#####   Package:
#####    pixiu: 0.67.*.20220301
#####
#### **Descriptions：**
    1.fix __remove_order__ pop bug

### [2022-02-26]
#### Version:
#####   Package:
#####    pixiu: 0.66.*.20220226
#####
#### **Descriptions：**
    1.Add is_dirty method to order
    2.API: add RunMode, CloseMultiOrders
    3.Defines: add RunModeValue

### [2022-02-24]
#### Version:
#####   Package:
#####    pixiu: 0.65.*.20220224
#####
#### **Descriptions：**
    1.Change error name: EID_EAT_MARGIN_CALL -> EID_EAT_NOT_ENOUGH_MONEY

### [2022-02-22]
#### Version:
#####   Package:
#####    pixiu: 0.64.*.20220222
#####
#### **Descriptions：**
    1.Add tags in order data 

### [2022-02-11]
#### Version:
#####   Package:
#####    pixiu: 0.63.*.20220211
#####
#### **Descriptions：**
    1.Add new testing 'test_ea_tester_func_load_lib'

### [2022-02-10]
#### Version:
#####   Package:
#####    pixiu: 0.62.*.20220210
#####
#### **Descriptions：**
    1.Add library function 
        ###[lib|library]=["PriceAction==0.1.0"]
    2.ea_base.py:
      1)Add method parse_script
    


### [2022-02-09]
#### Version:
#####   Package:
#####    pixiu: 0.61.*.20220209
#####
#### **Descriptions：**
    1.Remove OrderScope, using DataScope

### [2021-12-14]
#### Version:
#####   Package:
#####    pixiu: 0.60.*.20211114
#####
#### **Descriptions：**
    1.EA script support timezone
    2.ts_base: Add test_timezone

### [2021-12-11]
#### Version:
#####   Package:
#####    pixiu: 0.59.*.20211111
#####
#### **Descriptions：**
    1.Support auto loading script from tag
        pixiu -c pixiu.json -n testAUDUSD_A -s ../strategies/strategy_variant.py -p report -t strategy-variant -l strategy_compare.json
        or
        pixiu -c pixiu.json -n testAUDUSD_A -s ../strategies -p report -t strategy-variant -l strategy_compare.json


### [2021-11-26]
#### Version:K
#####   Package:
#####    pixiu: 0.58.*.20211126
#####
#### **Descriptions：**
    1.Update README.md/README.zh.md
    2.ea_tester.py:
      Modify notify output format

### [2021-11-25]
#### Version:
#####   Package:
#####    pixiu: 0.57.*.20211125
#####
#### **Descriptions：**
    1.Update README.md/README.zh.md
    2.ea_tester.py:
      Modify notify output format


### [2021-11-24]
#### Version:
#####   Package:
#####    pixiu: 0.56.*.20211124
#####
#### **Descriptions：**
    1.api.py, tester_api_v1.py:
      Add Notify


### [2021-11-16]
#### Version:
#####   Package:
#####    pixiu: 0.55.*.20211116
#####
#### **Descriptions：**
    1.Fix setup.py requires. 

### [2021-11-15]
#### Version:
#####   Package:
#####    pixiu: 0.54.0.20211115
#####
#### **Descriptions：**
    1.api.py, tester_api_v1.py:
      Add DeleteData, LoadData, SaveData
      Buy/Sell/ModifyOrder/CloseOrder add argument tags 
    2.tests:
      ts_base.py add data test
      ts_order_market.py add tags 
    3.api_base.py:
      Add uuid, hashlib 

### [2021-11-14]
#### Version:
#####   Package:
#####    pixiu: 0.53.0.20211114
#####
#### **Descriptions：**
    1.api.py, tester_api_v1.py:
      Ask, Bid, Time, Volume, Open, Close, Low, High add symbol
    2.order.py:
      Add from_uid, to_uid， group_uid, tags

### [2021-11-13]
#### Version:
#####   Package:
#####    pixiu: 0.52.0.20211113
#####
#### **Descriptions：**
    1.Add arguments : 
        --compare-wit-tag/-r, --tag/-t, --datafile/-l
      sample:
            1)  
               pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v1.py -p report -t strategy-v1 -l strategy_compare.json
               pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v2.py -p report -t strategy-v2 -l strategy_compare.json
               pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v3.py -p report -t strategy-v3 -l strategy_compare.json
               
               pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -t strategy-v1 -r strategy-v2 strategy-v3 -l strategy_compare.json
                +----+--------------------------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+--------------------+
                |    |                                      | testAUDUSD_A | testGBPUSD_A | testNZDUSD_A | testEURUSD_A | testUSDCHF_A | testUSDJPY_A | testUSDCAD_A | Total/Avg          |
                +----+--------------------------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+--------------------+
                | 1  | Init Balance(2.10.0)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
                | 1  | Init Balance(2.10.1)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
                | 1  | Init Balance(2.10.2)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
                ...
                | 7  | Balance(2.10.0)                      | 4988.31             | 5064.61             | 5041.77             | 5071.6              | 4994.96             | 4996.97             | 4996.94             | 35155.16 / 5022.17 |
                | 7  | Balance(2.10.1)                      | 5003.42 ↑           | 5061.26 ↓           | 5000.58 ↓           | 4965.65 ↓           | 5009.12 ↑           | 5033.44 ↑           | 4931.17 ↓           | 35004.64 / 5000.66 |
                | 7  | Balance(2.10.2)                      | 4981.59 ↓           | 5076.74 ↑           | 5000.58 ↓           | 4985.02 ↓           | 5023.02 ↑           | 5029.35 ↑           | 4965.34 ↓           | 35061.64 / 5008.81 |
                | 8  | Total Net Profit(2.10.0)             | -11.69              | 64.61               | 41.77               | 71.6                | -5.05               | -3.02               | -3.05               | 155.17 / 22.17     |
                | 8  | Total Net Profit(2.10.1)             | 3.42 ↑              | 61.26 ↓             | 0.58 ↓              | -34.35 ↓            | 9.14 ↑              | 33.44 ↑             | -68.84 ↓            | 4.65 / 0.66        |
                | 8  | Total Net Profit(2.10.2)             | -18.41 ↓            | 76.74 ↑             | 0.58 ↓              | -14.98 ↓            | 23.04 ↑             | 29.35 ↑             | -34.68 ↓            | 61.64 / 8.81       |
                | 9  | Total Net Profit Rate(2.10.0)        | -0.23 %             | 1.29 %              | 0.84 %              | 1.43 %              | -0.1 %              | -0.06 %             | -0.06 %             | 3.11 % / 0.44 %    |
                | 9  | Total Net Profit Rate(2.10.1)        | 0.07 % ↑            | 1.23 % ↓            | 0.01 % ↓            | -0.69 % ↓           | 0.18 % ↑            | 0.67 % ↑            | -1.38 % ↓           | 0.09 % / 0.01 %    |
                | 9  | Total Net Profit Rate(2.10.2)        | -0.37 % ↓           | 1.53 % ↑            | 0.01 % ↓            | -0.3 % ↓            | 0.46 % ↑            | 0.59 % ↑            | -0.69 % ↓           | 1.23 % / 0.18 %    |
                ...

               pixiu -c pixiu.json -n testUSDCAD_A -t strategy-v1 -r strategy-v2 strategy-v3 -l strategy_compare.json
                +----+--------------------------------------+---------------------+-------------------+
                |    |                                      | testUSDCAD_A | Total/Avg         |
                +----+--------------------------------------+---------------------+-------------------+
                | 1  | Init Balance(2.10.0)                 | 5000.0              | 5000.0 / 5000.0   |
                | 1  | Init Balance(2.10.1)                 | 5000.0              | 5000.0 / 5000.0   |
                | 1  | Init Balance(2.10.2)                 | 5000.0              | 5000.0 / 5000.0   |
                ...
                | 7  | Balance(2.10.0)                      | 4996.94             | 4996.94 / 4996.94 |
                | 7  | Balance(2.10.1)                      | 4931.17 ↓           | 4931.17 / 4931.17 |
                | 7  | Balance(2.10.2)                      | 4965.34 ↓           | 4965.34 / 4965.34 |
                | 8  | Total Net Profit(2.10.0)             | -3.05               | -3.05 / -3.05     |
                | 8  | Total Net Profit(2.10.1)             | -68.84 ↓            | -68.84 / -68.84   |
                | 8  | Total Net Profit(2.10.2)             | -34.68 ↓            | -34.68 / -34.68   |
                | 9  | Total Net Profit Rate(2.10.0)        | -0.06 %             | -0.06 % / -0.06 % |
                | 9  | Total Net Profit Rate(2.10.1)        | -1.38 % ↓           | -1.38 % / -1.38 % |
                | 9  | Total Net Profit Rate(2.10.2)        | -0.69 % ↓           | -0.69 % / -0.69 % |
                ...





### [2021-11-11]
#### Version:
#####   Package:
#####    pixiu: 0.51.0.20211111
#####
#### **Descriptions：**
    1.api_base:
      Add build-in function: max, min, all, any, ascii, bin, chr, divmod, enumerate, filter, format, hex, next, oct, ord, pow, reversed, sorted, sum
    2.main.py:
      Add argument: multiprocessing

### [2021-10-26]
#### Version:
#####   Package:
#####    pixiu: 0.50.0.20211026
#####
#### **Descriptions：**
    1.ea_tester.py:
        1) Fix report currency bug

### [2021-10-24]
#### Version:
#####   Package:
#####    pixiu: 0.49.0.20211024
#####
#### **Descriptions：**
    1.Using process pool

### [2021-10-23]
#### Version:
#####   Package:
#####    pixiu: 0.48.0.20211023
#####
#### **Descriptions：**
    1.Add support multiple test names:
     pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A ...


### [2021-10-19]
#### Version:
#####   Package:
#####    pixiu: 0.47.0.20211019
#####
#### **Descriptions：**
    1.ea_tester.py:
     1) Fix report total_net_profit_rate error.
    2.pxtester.py:
     1) parse_test_config: Add custom account

### [2021-10-18]
#### Version:
#####   Package:
#####    pixiu: 0.46.0.20211018
#####
#### **Descriptions：**
    1.ea_tester.py:
     1) Fix modify_order bug, if take_profit or stop_loss is None

### [2021-10-16]
#### Version:
#####   Package:
#####    pixiu: 0.45.0.20211016
#####
#### **Descriptions：**
    1.pxtester.py:
      1) Report add win rate

### [2021-10-15]
#### Version:
#####   Package:
#####    pixiu: 0.44.0.20211015
#####
#### **Descriptions：**
    1.pxtester.py:
      1) Add argument: print_log_type = account|order|ea|report

### [2021-10-14]
#### Version:
#####   Package:
#####    pixiu: 0.43.0.20211014
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) Fix bugs: __process_order__, close_all_orders call close_order error
      2) Fix bugs: max_drawdown calculation
    2.pxtester.py:
      1) on_end_execute: report output format

### [2021-08-25]
#### Version:
#####   Package:
#####    pixiu: 0.42.0.20210825
#####
#### **Descriptions：**
    1.ea_tester.py:
      1) __add_market_order__:
        new_order['comment'] = f"cuid#{new_order['uid']}|" 
        to
        new_order['comment'] = f"uid#{new_order['uid']}|"

### [2021-08-06]
#### Version:
#####   Package:
#####    pixiu: 0.41.0.20210806
#####
#### **Descriptions：**
    1.API 1 
      1) Add Plot 

### [2021-08-04]
#### Version:
#####   Package:
#####    pixiu: 0.40.0.20210804
#####
#### **Descriptions：**
    1.ea_tester.py:
        1).Change plot parameters to plot(chart_name, {series_name1: data, series_name2: data, ...})

### [2021-07-20]
#### Version:
#####   Package:
#####    pixiu: 0.39.0.20210720
#####
#### **Descriptions：**
    1.ea_tester.py:
        1).Add plot 

### [2021-07-16]
#### Version:
#####   Package:
#####    pixiu: 0.38.0.20210716
#####
#### **Descriptions：**
    1.Update API:
     1) GetOpenedOrderUIDs, GetPendingOrderUIDs, GetClosedOrderUIDs
       Add parameter: scope

### [2021-07-08]
#### Version:
#####   Package:
#####    pixiu: 0.37.0.20210708
#####
#### **Descriptions：**
    1.fix write_log bugs: parameters count


### [2021-06-07]
#### Version:
#####   Package:
#####    pixiu: 0.36.2.20210607
#####
#### **Descriptions：**
    1.fix dependencies bugs
       remove oeoeweb library
       add pymongo library
    2.fix sample.py, sample2.py errors.
    3.API add AcquireLock, ReleaseLock 

    
### [2021-06-04]
#### Version:
#####   Package:
#####    pixiu: 0.35.0.20210604
#####
#### **Descriptions：**
    1.Modify API:
     1) 
       def CloseOrder(self, uid, price, volume: float, slippage=None, arrow_color=None) -> (ErrorID, OrderResult)
       ->
       def CloseOrder(self, uid, volume=None, price=None, slippage=None, arrow_color=None) -> (ErrorID, OrderResult)
    2.fix:
      __valid_order__: EID_EAT_INVALID_ORDER_CLOSE_PRICE 
    3.Add:
      __order_close_price__


### [2021-06-03]
#### Version:
#####   Package:
#####    pixiu: 0.34.0.20210603
#####
#### **Descriptions：**
    1.fix bugs GetSymbolData('*') 
    2. 
      self.orders['ds'] -> order['__ds__']
      self.account_info['ds'] -> self.account_info['__ds__']
    3.Add build-in :
      datetime, timedelta, random

### [2021-06-01]
#### Version:
#####   Package:
#####    pixiu: 0.33.0.20210601
#####
#### **Descriptions：**
    1.add APIs:
      WaitCommand
    2.modify APIs:
      Buy, Sell, CloseOrder, ModifyOrder return order_uid -> OrderResult

### [2021-05-31]
#### Version:
#####   Package:
#####    pixiu: 0.32.0.20210531
#####
#### **Descriptions：**
    1.fix EATesterPrintCollector._call_print write_log bug

### [2021-05-30]
#### Version:
#####   Package:
#####    pixiu: 0.31.0.20210530
#####
#### **Descriptions：**
    1. get_url_data add headers

### [2021-05-29]
#### Version:
#####   Package:
#####    pixiu: 0.30.0.20210529
#####
#### **Descriptions：**
    1.Add output


### [2021-05-28]
#### Version:
#####   Package:
#####    pixiu: 0.29.0.20210528
#####
#### **Descriptions：**
    1.Struct project directories
    2.Complete README.txt


### [2021-05-27]
#### Version:
#####   Package:
#####    pixiu: 0.28.0.20210527
#####
#### **Descriptions：**
    1.Add load channel


### [2021-05-26]
#### Version:
#####   Package:
#####    pixiu: 0.27.0.20210526
#####
#### **Descriptions：**
    1.Add PXTester, main


### [2021-05-24]
#### Version:
#####   Package:
#####    pixiu: 0.26.0.20210524
#####
#### **Descriptions：**
    1. api add help doc string


### [2021-05-22]
#### Version:
#####   Package:
#####    pixiu: 0.25.0.20210522
#####
#### **Descriptions：**
    1.add language
    2.fix sl/tp error:
      ds[((ds['sl'] > 0) & (ds['sl_p'] <= 0)) | ((ds['tp'] > 0) & (ds['tp_p'] >= 0))]
    3.api:
        Dict - > UIDs
        def GetOpenedOrderUIDs(self, symbol: str = None)
        def GetPendingOrderUIDs(self, symbol: str = None)
        def GetClosedOrderUIDs(self, symbol: str = None)


### [2021-05-19]
#### Version:
#####   Package:
#####    pixiu: 0.24.0.20210519
#####
#### **Descriptions：**
    1.add test_pixiu set_test_result

### [2021-05-18]
#### Version:
#####   Package:
#####    pixiu: 0.23.0.20210518
#####
#### **Descriptions：**

### [2021-05-17]
#### Version:
#####   Package:
#####    pixiu: 0.22.0.20210517
#####
#### **Descriptions：**
    1.SymbolIndicator, SymbolPrice, SymbolTime, SymbolData arguments.


### [2021-05-15]
#### Version:
#####   Package:
#####    pixiu: 0.21.0.20210515
#####
#### **Descriptions：**


### [2021-05-13]
#### Version:
#####   Package:
#####    pixiu: 0.20.0.20210513
#####
#### **Descriptions：**



### [2021-05-11]
#### Version:
#####   Package:
#####    pixiu: 0.19.0.20210511
#####
#### **Descriptions：**
    1.fix ea_tester some bugs


### [2021-05-10]
#### Version:
#####   Package:
#####    pixiu: 0.18.0.20210510
#####
#### **Descriptions：**

### [2021-05-09]
#### Version:
#####   Package:
#####    pixiu: 0.17.0.20210509
#####
#### **Descriptions：**
    1. Buy, Sell, ModifyOrder remove arguments comment


### [2021-05-08]
#### Version:
#####   Package:
#####    pixiu: 0.16.0.20210508
#####
#### **Descriptions：**
    1.

### [2021-05-07]
#### Version:
#####   Package:
#####    pixiu: 0.15.0.20210507
#####
#### **Descriptions：**
    1. def GetSymbolData(self, symbol: str, timeframe: str, count: int)


### [2021-05-06]
#### Version:
#####   Package:
#####    pixiu: 0.14.0.20210506
#####
#### **Descriptions：**
    1. some fixs


### [2021-05-01]
#### Version:
#####   Package:
#####    pixiu: 0.13.0.20210501
#####
#### **Descriptions：**
    1.Add test open, modify, close in the EAT testing.

### [2021-04-30]
#### Version:
#####   Package:
#####    pixiu: 0.12.0.20210430
#####
#### **Descriptions：**
    1.Finish EAT's 7 tests.

### [2021-04-29]
#### Version:
#####   Package:
#####    pixiu: 0.11.0.20210429
#####
#### **Descriptions：**
    1.Add Account, Symbol Classes
    2.Add ts_order, ts_base


### [2021-04-28]
#### Version:
#####   Package:
#####    pixiu: 0.10.0.20210428
#####
#### **Descriptions：**
    1.Add some methods


### [2021-04-27]
#### Version:
#####   Package:
#####    pixiu: 0.9.0.20210427
#####
#### **Descriptions：**

### [2021-04-26]
#### Version:
#####   Package:
#####    pixiu: 0.8.0.20210426
#####
#### **Descriptions：**
    1. Add test_ea_tester_func_indicators
