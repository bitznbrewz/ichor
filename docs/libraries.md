# Ichor as a library

[Home](../README.md) · [Publishing guide](publishing.md)

All seven packages live in one Git repository. Install only the packages you call directly. Blood resolves the workspace dependencies at the same commit. Version `v0.1.0` targets the Blood 0.0.19 toolchain.

Each example below is a standalone test. Start a fresh library, choose an example and run its installation commands. Save the Blood block as `example_tests.blood` next to `package.blood`, then run `blood test`. Commit the generated `package.lock` in your own project for reproducible installs.

```sh
blood new reader --lib
cd reader
```

All packages except Daywalk declare `caps: []`. Daywalk requires an explicit `--caps Fs` grant. Its functions use `needs { std.sys.Fs }`, so a test can use `std.sys.MemFs` and a native program can use `std.sys.Host`. No package needs network access to build a site.

## Fangs

Read general lists and atoms with `parse` or `parse_many`. For simple config, `record` requires one list of key-value pairs and rejects duplicate keys. Quoted atoms support escapes. Line comments, nested block comments and expression comments are recognized. Use `quote` to serialize a string as one atom. Parse failures carry a `fangs.Error` with a `message` field.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/fangs --name fangs
blood pkg lock
```

```blood
namespace reader

test "read a configuration record" {
    let fields = fangs.record("((title \"The circular ruins\"))")?
    assert fields.get("title")? == "The circular ruins"
    assert (try fangs.parse("(open")).is_err()
}
```

## Marrow

Shared utilities cover names, dates, output paths, escaping and source locations. `marrow.Invalid` carries a message. A `marrow.Diagnostic` adds a source path, field and optional one-based line. `marrow.report` sorts and formats a vector of diagnostics. `validate_outputs` rejects path traversal, duplicates, case collisions and file-versus-directory conflicts.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/marrow --name marrow
blood pkg lock
```

```blood
namespace reader

test "derive a safe slug" {
    assert marrow.suggest_slug("Hello, Moon!")? == "hello-moon"
    assert marrow.escape_text("A < B") == "A &lt; B"
    assert (try marrow.validate_path("../outside")).is_err()
}
```

## Epitaph

Read a single YAML mapping between column-zero `---` delimiters. `body` is the remainder, with CRLF normalized. `line` is its first line in the original file. `text`, `flag` and `list` enforce the requested type. `keys` yields top-level keys in source order. `field` distinguishes missing, null, text, numeric, Boolean and collection values. `quote` escapes one YAML string. Epitaph is independent of Ichor’s post schema.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/epitaph --name epitaph
blood pkg lock
```

```blood
namespace reader

test "inspect YAML frontmatter" {
    let doc = epitaph.parse("---\ntitle: Notes\ntags: [print]\n---\nThe body.")?
    assert doc.line == 5 && doc.text("title")? == "Notes"
    assert doc.list("tags")? == ["print"] && !doc.flag("draft")?
}
```

## Gloss

`render` returns HTML, heading IDs, all emitted IDs, source-located links and diagnostics. Use `options.path` and `options.first_line` to preserve positions after processing frontmatter. `to_html` raises `marrow.Invalid` on rendering diagnostics. Raw HTML is omitted. Use Mirror for cross-document link validation. Set `cards: true` for [the optional domain-specific fences](publishing.md#markdown).

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/gloss --name gloss
blood pkg lock
```

```blood
namespace reader

test "reserve an ID in the surrounding HTML" {
    let doc = gloss.render("## Main\n\n[Jump](#main-2)", gloss.Options { reserved_ids: ["main"] })
    assert doc.ids.contains("main-2") && doc.links[0].target == "#main-2"
    assert gloss.to_html("**bold**")?.contains("<strong>bold</strong>")
}
```

## Mirror

Register literal output filenames and the IDs on each page with `page`. Register files with `asset`. A check resolves the target against the referring output filename, normalizes HTTP origins and checks internal fragments. Pass `true` as the third argument to `link` for an image. Checks never fetch external hosts. `defer_page` lets a failed parse suppress cascading unknown-page diagnostics.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/mirror --name mirror
blood pkg lock
```

```blood
namespace reader

test "check a URL against a site index" {
    let index = mirror.Index.new("https://example.org")?
    index.page("index.html", ["start"])?
    index.link("index.html", "https://EXAMPLE.org:443/#start")?
    assert (try index.link("index.html", "#absent")).is_err()
}
```

## Daywalk

`publish` accepts a vector of outputs and a `Destination`. `text` creates a text output. Add Marrow as a direct dependency to construct `marrow.Output` with `.Binary(bytes)` or `.Asset`. Provide an `assets` root for asset copies and list other inputs in `protect`. A successful call returns `.None` or a backup-cleanup warning. Validation and I/O errors are typed failures. Read [the replacement rules](publishing.md#checking-and-publishing) before using host storage.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/daywalk --name daywalk --caps Fs
blood pkg lock
```

```blood
namespace reader

test "replace a directory in memory" {
    provide { std.sys.MemFs } {
        let dest = daywalk.Destination { output: "out" }
        assert daywalk.publish([daywalk.text("note.txt", "ok")], dest)?.is_none()
        assert daywalk.read_text("out/note.txt")? == "ok"
    }
}
```

## Ichor

`plan` accepts a configuration, owned sources, an optional vector of public asset names and an optional draft flag. It returns sorted files and a summary or raises `marrow.Invalid`. `review` exposes structured diagnostics and only returns a plan when validation succeeds. Build configurations directly or load an S-expression with `parse_config`. Use `source` for the default diagnostic path or supply a custom `ichor.Source`.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/ichor --name ichor
blood pkg lock
```

```blood
namespace reader

test "compile a whole site in memory" {
    let cfg = ichor.Config { title: "Night", base: "https://example.org" }
    let post = ichor.source("first", "---\ntitle: Notes\ndate: 2026-02-01\n---\nHi.")
    let site = ichor.plan(cfg, [move post])?
    assert site.summary.articles == 1
}
```

## Combine Ichor and Daywalk

The plan contains generated files and references to assets. The CLI supplies the filesystem only at input and publication time. This lets the same publishing code run with a real or in-memory filesystem.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/ichor --name ichor
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/daywalk --name daywalk --caps Fs
blood pkg lock
```

```blood
namespace reader

test "plan and publish without a temporary directory" {
    provide { std.sys.MemFs } {
        let cfg = ichor.parse_config("((title Notes)(base_url https://example.org))")?
        let site = ichor.plan(cfg, [])?
        let dest = daywalk.Destination { output: "www" }
        assert daywalk.publish(site.files, dest)?.is_none()
        assert daywalk.read_text("www/index.html")?.contains("Notes")
    }
}
```

## Check Markdown without the site generator

Pass the first body line from Epitaph to Gloss and hand the collected IDs and links to Mirror. The example reports the link at line six of the input, including the metadata. For multiple documents register all pages first, then inspect each document’s links.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/epitaph --name epitaph
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/gloss --name gloss
blood pkg add github:bitznbrewz/ichor@v0.1.0 --path pkg/mirror --name mirror
blood pkg lock
```

```blood
namespace reader

test "report a broken fragment at its original line" {
    let source = "---\ntitle: Notes\n---\n## Moonrise\n\n[Gone](#no-such-heading)"
    let post = epitaph.parse(source)?
    let doc = gloss.render(post.body, gloss.Options { first_line: post.line })
    let index = mirror.Index.new("https://example.org")?
    index.page("notes/index.html", doc.ids.items_view().to_vec())?
    let issues = doc.issues
    index.inspect("notes.md", "notes/index.html", doc.links, mut issues)
    assert issues.len() == 1 && issues[0].line == 6
    assert issues[0].message.contains("no-such-heading")
}
```
