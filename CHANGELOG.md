# Changelog

## v0.2.0

- Run `ichor serve` after a build for a local preview on `127.0.0.1:8000`. Select the project, output directory and port with `--root`, `--output` and `--port`. Rebuild in another terminal to refresh the preview.
- Serve directory indexes, binary assets and custom 404 pages. The server restricts access to marked output directories and refuses hidden paths and symlinks.
- Use `ichor.preview.serve` with a `Files` layer to resolve GET and HEAD requests in your own app. Existing library users need no new capabilities or dependencies.

## v0.1.2

### One library and one CLI

**Breaking change for library users.** Install `github:bitznbrewz/ichor@v0.1.2` once at the repository root. Plan sites with `ichor` and use `ichor.markdown`, `ichor.frontmatter` and `ichor.links` independently. Shared types live under `ichor`. The configuration parser is private and filesystem publishing now belongs to the CLI.

The library needs no filesystem permissions. Existing CLI commands, project files, output markers and locks remain compatible. See the [migration guide](docs/libraries.md#upgrading-from-v010) for the old package names and replacements.

### Fixes

- Keep paragraph text intact when a footnote-like label follows it. Handle quoted and indented notes, ordered lists, adjacent punctuation, code spans and line endings consistently.
- Preserve TeX around inequalities, invalid link syntax and trailing spaces. Count backslashes before a table’s closing pipe and report the right line after multiline destinations.
- Keep IPv6 brackets in links and image URLs. Encode literal percent signs while preserving valid escapes.
- Respect explicit YAML types, reject invalid tags and validate list text. A string such as `!!str "false"` cannot act as a draft flag.
- Report asset collisions alongside independent link errors. New projects ignore `/preview/`. Add this rule to existing projects if you use `--drafts --output preview`.
- Allow the macOS `/tmp` alias as an output parent while rejecting arbitrary symlinks and protected paths.
- Copy media through the filesystem without loading the whole asset into the renderer.
- Display zero infill as `0%` even when the input is negative zero.

## v0.1.0

First release of Ichor, a static site generator and seven reusable packages for Blood 0.0.19.

- Start a journal with `ichor init` and scaffold a draft with `ichor new`.
- Check local links, IDs, images, metadata and generated paths offline before building.
- Build static articles, tag archives, RSS, Atom, a sitemap and an original responsive theme.
- Render Markdown from a file or stdin with `ichor render`.
- Install the planner, S-expression reader, YAML frontmatter parser, Markdown renderer, URL checker, shared types or staged publisher independently.

See the [quick start](README.md), [publishing guide](docs/publishing.md) and [tested package examples](docs/libraries.md).
