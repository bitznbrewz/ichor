# Ichor

A static site generator written in [Blood](https://github.com/anomalyco/blood). Turn Markdown into a journal with tag archives, highlighted code, footnotes, RSS, Atom and a sitemap. Run the whole site through a link checker before replacing a single file.

Ichor ships as one native executable and [one Blood library](docs/libraries.md). The starter uses local CSS, inline artwork and system fonts. It needs no JavaScript or network connection to render.

![The Night Letters starter, with a castle silhouetted against a red moon and a list of posts](docs/starter.png)

## Build the CLI

Use [Blood 0.0.19](https://github.com/anomalyco/blood) and Git. The first build fetches the pinned Markdown, YAML and HTTP packages and their dependencies.

```sh
git clone https://github.com/bitznbrewz/ichor.git
cd ichor
git switch --detach v0.2.0
blood pkg fetch
mkdir -p bin
blood build --release app.main -o bin/ichor
export PATH="$PWD/bin:$PATH"
ichor --version
cd ..
```

The executable is self-contained. To keep it on your path, copy it to a directory on `PATH`.

## Start a journal

```sh
ichor init journal
cd journal
ichor check
ichor build
ichor serve
```

Open [127.0.0.1:8000](http://127.0.0.1:8000/). Run `ichor build` in another terminal after edits, then refresh the page. Stop the server with Ctrl-C. Use `ichor init journal --bare` to skip the example posts.

Edit `site.sexp` to set your title and public origin before deploying. Override the theme in `public/site.css`. All page URLs are relative to the root of your domain.

```sh
ichor new "A little night music" --tags music,notes
ichor check --drafts
ichor build --drafts --output preview
ichor serve --output preview --port 8080
```

The new post lives at `content/a-little-night-music.md`. Change `draft: true` to `draft: false` when ready. Run `ichor build` and deploy the contents of `dist/`. A draft build includes drafts in the listings and feeds, so keep preview output private.

New journals ignore `/preview/` in Git. For an older journal, add `/preview/` to its `.gitignore` before previewing drafts. This rule covers generated files only. Keep private source Markdown out of public repositories too.

See [the publishing guide](docs/publishing.md) for configuration, metadata, validation, fenced blocks and output safety. Run `ichor help build` for command options.

## Just need Markdown?

```sh
printf '## After midnight\n\nHello, **reader**.\n' | ichor render -
ichor render --frontmatter content/a-little-night-music.md
```

## Use the library

Add Ichor once to a Blood project. Rendering, frontmatter, link checks and site planning all work without filesystem or network permissions.

```sh
blood pkg add github:bitznbrewz/ichor@v0.2.0
blood pkg lock
```

```blood
namespace reader

test "render a post and check its fragment" {
    let post = ichor.frontmatter.parse("---\ntitle: Notes\n---\n## Main\n\n[Jump](#main)")?
    let body = ichor.markdown.render(post.body)
    let index = ichor.links.Index.new("https://example.org")?
    index.page("index.html", body.ids.items_view().to_vec())?
    index.check("index.html", body.links[0])?
}
```

| Task | Start with |
| --- | --- |
| Plan a site or collect diagnostics | `ichor.plan`, `ichor.review` |
| Read the project settings or generate a draft | `ichor.parse_config`, `ichor.draft` |
| Render Markdown and collect links and IDs | `ichor.markdown.render` |
| Read typed YAML metadata | `ichor.frontmatter.parse` |
| Check links and images offline | `ichor.links.Index` |
| Write a site to disk | `ichor build` in the CLI |
| Preview a built site locally | [`ichor serve`](docs/publishing.md#local-preview) or [`ichor.preview.serve`](docs/libraries.md#preview-a-site) |

Upgrading from the original seven packages? [See the migration guide](docs/libraries.md#upgrading-from-v010). The CLI commands and existing output directories continue to work.

[Library examples](docs/libraries.md) · [Contributing and tests](CONTRIBUTING.md) · [Changes](CHANGELOG.md)

## License

[MIT](LICENSE). The generated Unicode tables also carry the [Unicode License v3](src/markdown/UNICODE-LICENSE.txt).
