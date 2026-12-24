# Publishing with Ichor

[Home](../README.md) · [Library examples](libraries.md)

## Project layout

Run `ichor init journal` to create a project. The target must be new or empty, apart from an optional `.git` entry. For an empty project, use `--bare`. The starter includes two original example posts with working cross-links.

```text
journal/
  site.sexp
  content/
    last-light.md
    tiny-programs.md
  public/
    site.css
  .gitignore
```

Commands default to the current directory. Pass `--root journal` to `check`, `build` or `new` when running from elsewhere. The CLI reads top-level, non-hidden `content/*.md` files. Each file's stem is its slug. The public directory is recursive. Hidden files and directories are skipped. Keep any private material outside `public/`.

## Settings

```lisp
((title "Night Letters")
 (description "Field notes on books, code and the hours after dark.")
 (base_url "https://example.org")
 (author "The Night Editor")
 (lang en)
 (accent "#a02f38")
 (cards false))
```

`title` and `base_url` are required. The URL must be an HTTP or HTTPS origin, optionally ending in `/`. Paths, credentials, queries and fragments are rejected. Site links start at `/`, so use a host that serves the site at its root. A project subdirectory such as `example.org/my-project/` is unsupported.

The other settings are optional. The default language is `en`. Set `accent` to a six-digit hex color with sufficient contrast against the page. `cards` enables extra fenced blocks. Duplicate and unknown keys fail validation.

The built-in style is emitted as `theme.css`. When present, `public/site.css` loads after it. This makes a small override enough to change the character of the whole journal.

```css
:root {
  --paper: #ffffff;
  --ink: #20252c;
  --serif: Georgia, serif;
}

.landscape { display: none; }
```

## Posts

```sh
ichor new "Notes from the bell tower" --date 2026-10-15 --tags music,notes
```

This creates `content/notes-from-the-bell-tower.md` without overwriting an existing file. The date defaults to the local calendar day. Use `--slug` to supply a filename stem, especially for a title without ASCII letters or digits.

```markdown
---
title: "Notes from the bell tower"
date: 2026-10-15
description: "How a bell carries across the river."
tags: ["music", "notes"]
draft: false
featured: true
---

## The first bell

At midnight the water was still.[^river]

[More notes](/tags/notes/) · [Back to this heading](#the-first-bell)

[^river]: We listened from the south bank.
```

Begin and end the YAML mapping with `---` at column zero. A title and valid `YYYY-MM-DD` date are required. Quote strings that look like YAML booleans, numbers or nulls, including tags such as `"yes"`. Duplicate keys, aliases, merge keys, multiple documents and unknown post fields are rejected. In particular, a misspelled `draft` field cannot silently publish a draft.

Use a Boolean such as `draft: true` or `draft: false`. Both `"false"` and `!!str "false"` are strings. Explicit YAML core tags take precedence over implicit conversion. Unsupported tags and values incompatible with their tag fail validation.

| Field | Meaning |
| --- | --- |
| `title` | Nonempty string shown in the page title, listings and feeds |
| `date` | Calendar day used for ordering and feed timestamps |
| `description` | Optional text shown in listings, article introductions and feeds |
| `tags` | List of strings, deduplicated and sorted |
| `draft` | Defaults to false. Set true to exclude it from normal builds |
| `featured` | Include in the featured section as well as the full listing |
| `image` | Literal image path relative to `public/`, e.g. `images/cover 1.png` |
| `canonical` | Absolute HTTP(S) canonical URL for a local article |
| `url` | Absolute HTTP(S) URL for a link to an external post |
| `external` | Defaults to true when `url` is present. Explicit true requires `url` |

Slugs and tags contain up to 100 lowercase ASCII letters, digits and hyphens. Slugs also allow underscores. Separators cannot begin or end a name. Tags cannot contain consecutive hyphens. Dates sort newest first, with slugs breaking ties. Future dates do not schedule publication.

External posts appear in the lists and feeds. They have no local article or sitemap entry. Their Markdown bodies are ignored. Omit `image` and `canonical` for these posts.

```yaml
---
title: "An essay elsewhere"
date: 2026-10-20
url: "https://example.net/essay/"
tags: ["reading"]
---
```

## Markdown

Ichor supports headings with stable IDs, footnotes with backlinks, tables, lists, task markers, block quotes and fenced code. Raw HTML is omitted. TeX delimiters and math fences are preserved as escaped math source, with no client-side typesetter bundled.

Start footnote definitions in their own block. A label immediately after a line of paragraph text stays literal. Indent later paragraphs by four spaces or a tab. An unindented list starts outside the note.

```markdown
The moon was already high.[^moon]

[^moon]: First paragraph.

    A second paragraph in the same note.
```

An article reserves `top` and `main` for the shell. Repeated headings get suffixes such as `-2` and `-3`. Use `/#posts` for the home listing and `/posts/slug/#heading` for a section in another post. A Markdown image uses a URL such as `![Cover](/images/cover%201.png)`. The corresponding metadata field uses the literal filename.

Code fences have build-time highlighting for Blood, OCaml, shell, Python, JavaScript, TypeScript, YAML, JSON, G-code and diffs. Other languages render as escaped code. Callouts can be `note`, `tip` or `warning` and may contain Markdown.

````markdown
```callout tip
Use **one** heading for each step.
```
````

Enable `(cards true)` or pass `--cards` to `ichor render` to interpret the following two additional YAML fences. With cards disabled they remain code samples.

````markdown
```print-spec
printer: Example FDM
material: PLA
nozzle_mm: 0.4
layer_height_mm: 0.2
infill_percent: 15
print_time: 2h 10m
filament_g: 42
notes: Use a cool plate.
```

```vlan-table
- id: 10
  name: Studio
  subnet: 192.0.2.0/24
  gateway: 192.0.2.1
  purpose: Workshop
```
````

A print card requires printer, material, nozzle, layer height and infill. Infill is a percentage from 0 to 100. Other measurements must be positive. Each VLAN row needs an integer ID from 1 to 4094, a name and a subnet. Gateway and purpose are optional text.

## Checking and publishing

```sh
ichor check
ichor check --drafts
ichor build
ichor build --drafts --output preview
```

`check` builds the same in-memory plan as `build` and never writes output. It reports source paths, fields and line numbers where available. All posts are parsed, including drafts. Only visible posts enter the link graph and output. A published post linking to a draft fails the ordinary check. A draft-inclusive check can pass in that situation, so run the ordinary check before publication.

Draft builds include unpublished posts in HTML, feeds and the sitemap. Keep that directory private. New journals ignore `/preview/` in Git. Add the same rule to older journals, or ignore the custom directory you pass to `--output`. An ignore rule does not remove files already tracked by Git.

Ichor validates HTTP(S) authorities offline. It checks relative, root-relative, protocol-relative and same-origin absolute references against the output tree. Internal article fragments have to match actual generated IDs. Remote availability, remote fragments and image contents are outside its scope. Images in metadata use literal filenames and recognized image extensions.

`build` writes a complete tree into a sibling directory, then swaps it into place. The default target is `dist/`. A relative `--output` is resolved from the project root. The parent directory must exist. The tree contains the home page, `posts/<slug>/`, `tags/`, `tags/<tag>/`, `404.html`, `rss.xml`, `atom.xml`, `sitemap.xml`, `theme.css`, `seal.svg`, `.nojekyll`, a management marker and the public files. Reserve these paths. An empty Atom feed uses the Unix epoch for its required update timestamp.

**Treat the output directory as disposable.** Each successful build replaces it, removing stale files. Ichor accepts absent, empty or previously marked destinations. `--force` explicitly replaces a nonempty unmarked directory, including all of its contents. It cannot override checks against the current directory, its ancestors, project inputs, symlinks or the project’s Git metadata. Avoid using it for deployment.

Ichor keeps the original `.daywalk-output` marker so builds can replace sites generated by earlier versions. A `.daywalk-publish.lock` directory serializes publishes sharing a parent. Two renames are required, so readers can briefly see a missing directory. An ordinary second-rename failure triggers a rollback. A power loss or abrupt termination can leave a lock, a staging directory or a backup. Inspect those before recovery, ensure no writer is active, then restore the backup if necessary. Use a private build directory with trusted writers. The path checks do not defend against another process racing to replace filesystem components.

## Local preview

Run `ichor serve` after `ichor build` and open [127.0.0.1:8000](http://127.0.0.1:8000/). The server binds only to IPv4 loopback. Use `--port 0` to choose a free port and print the URL. Stop it with Ctrl-C.

To preview drafts separately from the files you will publish, use the same output path for both commands.

```sh
ichor build --root journal --drafts --output preview
ichor serve --root journal --output preview --port 8080
```

The server reads the current build on each request. After editing a source file, rerun the build in another terminal and reload the page. If a build fails validation, the last successful output stays available.

Only a directory carrying Ichor’s output marker can be served. Directory URLs resolve to `index.html`, missing pages use `404.html` with a 404 status, and hidden paths and symlinks are inaccessible. The server handles GET and HEAD, buffers each file in memory and sends `Cache-Control: no-store`. Use it on a trusted development machine. Deploy static files to your hosting provider for production.
