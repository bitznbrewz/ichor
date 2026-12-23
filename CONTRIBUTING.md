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

The consumer test reads the executable examples from [the library guide](docs/libraries.md). It creates an isolated Git tag from tracked files, so stage new files before running it. It then builds a new Blood library for each example and uses the package manager to install exactly the dependencies listed. Run `python3 tools/consumers.py --github` to test the public Git tag instead.

## Where changes belong

- `app/` owns command-line arguments, stdin, the clock and the starter project.
- `pkg/ichor/` owns the project schema, links between pages, listings, feeds, HTML and CSS. Keep the planner independent of filesystem access.
- `pkg/gloss/` turns Markdown events into HTML and records IDs, references and source positions. The generated Unicode case-fold and punctuation tables have a [separate notice](pkg/gloss/UNICODE-LICENSE.txt). Rebuild them with `python3.15 tools/unicode.py` using Unicode 17.0.0.
- `pkg/epitaph/` and `pkg/fangs/` parse their respective formats without imposing the site’s schema.
- `pkg/mirror/` validates an in-memory index. Checks must work offline.
- `pkg/daywalk/` handles filesystem effects. Add a `std.sys.MemFs` test for a new success or failure path.
- `pkg/marrow/` contains the shared data types, validation and escaping functions.

For an API change, update the corresponding guide examples and include a failing-input test. Keep example sites and test data independent of private content.
