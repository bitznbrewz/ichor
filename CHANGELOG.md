# Changelog

## v0.1.1

This patch keeps the seven existing package paths and the CLI commands.

- Keep paragraph text intact when a footnote-like label follows it. Handle quoted and indented notes, ordered lists, adjacent punctuation, code spans and line endings consistently.
- Preserve TeX around inequalities, invalid link syntax and trailing spaces. Count backslashes before a table’s closing pipe and report the right line after multiline destinations.
- Keep IPv6 brackets in links and image URLs. Encode literal percent signs while preserving valid escapes.
- Respect explicit YAML types, reject invalid tags and validate list text. A string such as `!!str "false"` cannot act as a draft flag.
- Report asset collisions alongside independent link errors. New projects ignore `/preview/`. Add this rule to existing projects if you use `--drafts --output preview`.
- Allow the macOS `/tmp` alias as an output parent while rejecting arbitrary symlinks and protected paths.
- Display zero infill as `0%` even when the input is negative zero.

## v0.1.0

First release of Ichor, a static site generator and seven reusable packages for Blood 0.0.19.

- Start a journal with `ichor init` and scaffold a draft with `ichor new`.
- Check local links, IDs, images, metadata and generated paths offline before building.
- Build static articles, tag archives, RSS, Atom, a sitemap and an original responsive theme.
- Render Markdown from a file or stdin with `ichor render`.
- Install the planner, S-expression reader, YAML frontmatter parser, Markdown renderer, URL checker, shared types or staged publisher independently.

See the [quick start](README.md), [publishing guide](docs/publishing.md) and [tested package examples](docs/libraries.md).
