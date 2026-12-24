# Ichor as a Blood library

[Home](../README.md) · [Publishing guide](publishing.md) · [Migration](#upgrading-from-v010)

One dependency provides the site planner, Markdown renderer, YAML reader, offline link index and preview routing. Ichor v0.2.0 targets Blood 0.0.19. The library works with `caps: []` in the consuming project. Only the CLI depends on Blood’s HTTP package, opens sockets and accesses the filesystem.

## Install

Start a new library or run the last two commands in an existing project.

```sh
blood new reader --lib
cd reader
blood pkg add github:bitznbrewz/ichor@v0.2.0
blood pkg lock
```

Save any example below as `example_tests.blood` next to `package.blood` and run `blood test`. For an existing project, use its namespace in place of `reader`. Commit `package.lock` for reproducible installs.

## Plan a site

`ichor.plan` accepts a configuration, owned sources, optional public asset names and an optional `drafts` flag. It returns sorted files and a summary. Invalid input raises `ichor.Invalid`.

```blood
namespace reader

test "plan a whole site in memory" {
    let cfg = ichor.parse_config("((title Notes)(base_url https://example.org))")?
    let post = ichor.source("first", "---\ntitle: Notes\ndate: 2026-02-01\n---\n## Hello")
    let site = ichor.plan(cfg, [move post], ["site.css"])?
    assert site.summary.articles == 1 && site.summary.assets == 1
    let found = false
    for file in site.files {
        if file.path == "posts/first/index.html" && file.data is .Generated(html) {
            found = html.contains("id=\"hello\"")
        }
    }
    assert found
}
```

Each `ichor.Output` has a relative `path` and an `ichor.Artifact`. The planner emits `.Generated(text)` for rendered files and `.Asset` for files the publisher should copy from the public directory. A custom publisher can supply `.Binary(bytes)`. Use `ichor build` to stage and replace a site on disk.

## Collect diagnostics

Use `ichor.review` to inspect problems individually. A failed review never exposes a partial plan. `ichor.source` derives a diagnostic path from the slug. Supply an `ichor.Source` with a custom path to point back to your own input.

```blood
namespace reader

test "review independent errors in one pass" {
    let cfg = ichor.Config { title: "Notes", base: "https://example.org" }
    let post = ichor.source("lost", "---\ntitle: Lost\ndate: 2026-01-01\n---\n[Gone](/gone/)")
    let result = ichor.review(cfg, [move post], ["theme.css"])
    assert result.site.is_none()
    let errors = ichor.report(move result.issues)
    assert errors.contains("duplicate destination") && errors.contains("lost.md:5 [link]")
}
```

## Create and read drafts

The YAML delimiters must start in column zero. Fields have typed accessors. A missing flag uses its default and a missing list returns an empty vector. Use `field` to distinguish missing values, nulls, strings, numbers, flags, lists and mappings. The first line of the body is one-based.

```blood
namespace reader

test "generate frontmatter without touching the filesystem" {
    let slug = ichor.suggest_slug("Hello, Moon!")?
    let source = ichor.draft("Hello, Moon!", "2026-01-01", ["ink", "yes"])?
    let post = ichor.frontmatter.parse(source)?
    assert slug == "hello-moon" && post.flag("draft")?
    assert post.text("title", true)? == "Hello, Moon!"
    assert post.list("tags")? == ["ink", "yes"]
    assert post.field("tags") is .List && post.field("other") is .Missing
}
```

## Render Markdown

`ichor.markdown.render` returns HTML, headings, every emitted ID, source-located links and diagnostics. Reserve IDs already present in a page template to avoid duplicate anchors. `to_html` returns just the HTML and fails on diagnostics. Raw HTML is omitted. Set `cards: true` for the [optional domain-specific fences](publishing.md#markdown).

```blood
namespace reader

test "reserve page IDs and render fragments" {
    let doc = ichor.markdown.render("## Main\n\n[Jump](#main-2)", ichor.markdown.Options {
        reserved_ids: ["main"]
    })
    assert doc.ids.contains("main-2") && doc.links[0].target == "#main-2"
    assert ichor.markdown.to_html("**bold**")?.contains("<strong>bold</strong>")
}
```

## Check links and images

Register output filenames with `page` or `asset`. Fragment checks use the IDs actually emitted by the renderer. The optional third argument to `link` marks an image. The index parses remote HTTP(S) authorities and checks same-origin destinations without making network requests.

```blood
namespace reader

test "check a URL against the site" {
    let index = ichor.links.Index.new("https://example.org")?
    index.page("index.html", ["start"])?
    index.asset("cover.png")?
    index.link("index.html", "https://EXAMPLE.org:443/#start")?
    index.link("index.html", "/cover.png", true)?
    assert (try index.link("index.html", "#absent")).is_err()
}
```

## Keep original line numbers

Pass `post.line` to the renderer when you strip frontmatter. For multiple documents, register all pages before inspecting links.

```blood
namespace reader

test "report a broken fragment at its original line" {
    let source = "---\ntitle: Notes\n---\n## Moonrise\n\n[Gone](#no-such-heading)"
    let post = ichor.frontmatter.parse(source)?
    let doc = ichor.markdown.render(post.body, ichor.markdown.Options { first_line: post.line })
    let index = ichor.links.Index.new("https://example.org")?
    index.page("notes/index.html", doc.ids.items_view().to_vec())?
    let issues = doc.issues
    index.inspect("notes.md", "notes/index.html", doc.links, mut issues)
    assert issues.len() == 1 && issues[0].line == 6
    assert issues[0].message.contains("no-such-heading")
}
```

## Read YAML in custom blocks

Standalone mappings use the same typed accessors as post metadata. `each_mapping` visits each entry of a YAML sequence with its zero-based index.

```blood
namespace reader

test "read structured data" {
    let config = ichor.frontmatter.parse_mapping("title: !!str true")?
    assert config.text("title")? == "true"
    let names: Vec<str> = []
    ichor.frontmatter.each_mapping("- name: Ink\n- name: Paper") { row, index =>
        assert index == names.len()
        names.push(row.text("name", true)?)
    }?
    assert names == ["Ink", "Paper"]
}
```

## Preview a site

Pass the raw URL path, the query without its leading `?`, the Host header and the listening port to `ichor.preview.serve`. Supply a `Files` layer that reads relative paths beneath your generated root. A map, a site plan or a directory can back this layer. When using files on disk, reject symlinks and non-regular files. The [CLI adapter](../app/serve.blood) shows how to do that with a published site.

```blood
namespace reader

priv layer Journal: ichor.preview.Files {
    fn read(path: str) -> Option<Vec<u8>> {
        if path == "notes/index.html" { return .Some(std.bytes.of_str("<h1>Notes</h1>")) }
        .None
    }
}

test "preview a page in memory" {
    provide { Journal } {
        let request = ichor.preview.Request { host: "localhost:8000", port: 8000, path: "/notes/" }
        let reply = ichor.preview.serve(request)
        assert reply.status == 200
        assert reply.body == std.bytes.of_str("<h1>Notes</h1>")
    }
}
```

The resolver accepts `localhost` and `127.0.0.1` on the supplied port. For GET or HEAD, return the status, content type and any nonempty `location` as the Location header. Send the body only for GET. Missing files use your `404.html` when available. A request for `/notes` redirects to `/notes/` if the index exists.

## Upgrading from v0.1.0

**This version changes the package API.** Existing site projects can use the same CLI commands, settings, content and output directories. Blood clients should remove their old Ichor package declarations, add the root dependency above, update call sites and regenerate the lockfile. No `--path`, `--name` or `--caps` flags are required. Keep any capabilities your own application uses.

| Previous package | v0.2.0 |
| --- | --- |
| `ichor` from `pkg/ichor` | `ichor` from the repository root |
| `marrow` | Shared types and helpers such as `ichor.Invalid`, `ichor.Diagnostic`, `ichor.Output` and `ichor.suggest_slug` |
| `gloss` | `ichor.markdown.render`, `to_html`, `Options` and `Document` |
| `epitaph` | `ichor.frontmatter.parse`, `quote` and typed document accessors. `.List` carries no parser handle. |
| `mirror` | `ichor.links.Index` and `ichor.links.parse_url` |
| `fangs` | Use `ichor.parse_config` for site settings. The S-expression parser is private. |
| `daywalk` | Use `ichor build` for filesystem publishing or consume `ichor.Plan.files` in your own application. |

Keep the [v0.1.0 packages](https://github.com/bitznbrewz/ichor/blob/v0.1.0/docs/libraries.md) pinned if you need standalone S-expression parsing, direct access to the former publishing API or the low-level rendering helpers.
