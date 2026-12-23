# Working on Ichor

Use Blood 0.0.19 from [anomalyco/blood](https://github.com/anomalyco/blood). Git is required to fetch packages. Python 3 is used by the optional host and installation tests.

## Build and test

```sh
blood pkg fetch
blood check
blood test
blood lint
mkdir -p bin
blood build --release app.main -o bin/ichor
python3 tools/smoke.py
python3 tools/consumers.py
```

The compiler and the three built-in package dependencies are pinned in `workspace.blood` and `package.lock`. Commit lockfile updates alongside intentional dependency changes. This version of the compiler emits a large-copy advisory about the `md.Entities` table in the upstream Markdown package.

The ordinary suite runs in Blood. A more thorough pass exercises generated inputs, optimized code and guard pages.

```sh
blood test --seeds 512
blood test --release --skip-tag tape
blood test --guard --skip-tag tape
```

The property tests use `std.Tape` in the VM. The native runs exclude those tests because this version of Blood only injects tapes in the VM.

The host smoke test creates a temporary journal, checks actual output links and IDs, parses the XML, compares repeated builds byte for byte and exercises failed publication. Pass a binary path to test a different build.

The consumer test installs the root package from a disposable Git tag and runs the Blood examples in [the README](README.md) and [the library guide](docs/libraries.md). It copies tracked files, including staged additions and current edits. It also checks a client named `mirror` for regressions in dependency naming. Use `python3 tools/consumers.py --github` after publishing to verify the public tag.

## Where changes belong

The workspace contains one pure library at the root and a CLI under `app/`. Keep `package.blood` free of filesystem capabilities. All code that reads or writes files belongs in the CLI.

- `src/site/` contains the site schema, planner, routes, feeds, HTML and CSS. `src/config/` contains the private S-expression parser behind `ichor.parse_config`.
- `src/common/` holds shared Ichor types, validation, escaping and diagnostics.
- `src/markdown/` renders Markdown and collects anchors, links and source locations. Rebuild its Unicode 17.0.0 tables with `python3.15 tools/unicode.py`. Retain the [Unicode license](src/markdown/UNICODE-LICENSE.txt).
- `src/frontmatter/` parses metadata and YAML records. Keep YAML implementation types private.
- `src/links/` validates an in-memory index offline.
- `app/` owns argument handling, stdin, clock access and scaffolding. `app/publish/` loads assets and stages output replacement. Cover new filesystem paths with `std.sys.MemFs` tests and keep the existing output marker and lock compatible.

For an API change, update the guide and include a failing-input test. Keep examples and fixtures independent of private content.
