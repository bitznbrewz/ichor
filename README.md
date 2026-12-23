# Ichor

A static site generator written in [Blood](https://github.com/anomalyco/blood). Turn Markdown into a journal with tag archives, highlighted code, footnotes, RSS, Atom and a sitemap. Run the whole site through a link checker before replacing a single file.

Ichor ships as one native executable and [seven independently installable Blood libraries](docs/libraries.md). The starter uses local CSS, inline artwork and system fonts. It needs no JavaScript or network connection to render.

![The Night Letters starter, with a castle silhouetted against a red moon and a list of posts](docs/starter.png)

## Build the CLI

Use [Blood 0.0.19](https://github.com/anomalyco/blood) and Git. The first build fetches the pinned Markdown and YAML packages.

```sh
git clone https://github.com/bitznbrewz/ichor.git
cd ichor
git switch --detach v0.1.1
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
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [localhost:8000](http://127.0.0.1:8000/). Python is optional and only serves the built files in this example. Use `ichor init journal --bare` to skip the example posts.

Edit `site.sexp` to set your title and public origin before deploying. Override the theme in `public/site.css`. All page URLs are relative to the root of your domain.

```sh
ichor new "A little night music" --tags music,notes
ichor check --drafts
ichor build --drafts --output preview
```

The new post lives at `content/a-little-night-music.md`. Change `draft: true` to `draft: false` when ready. Run `ichor build` and deploy the contents of `dist/`. A draft build includes drafts in the listings and feeds, so keep preview output private.

New journals ignore `/preview/` in Git. For an older journal, add `/preview/` to its `.gitignore` before previewing drafts. This rule covers generated files only. Keep private source Markdown out of public repositories too.

See [the publishing guide](docs/publishing.md) for configuration, metadata, validation, fenced blocks and output safety. Run `ichor help build` for command options.

## Just need Markdown?

```sh
printf '## After midnight\n\nHello, **reader**.\n' | ichor render -
ichor render --frontmatter content/a-little-night-music.md
```

You can also use the renderer as a Blood library, with no filesystem access.

```sh
blood pkg add github:bitznbrewz/ichor@v0.1.1 --path pkg/gloss --name gloss
blood pkg lock
```

```blood
let doc = gloss.render("## Main\n\n[Jump](#main-2)", gloss.Options { reserved_ids: ["main"] })
assert doc.ids.contains("main-2")
assert doc.links[0].target == "#main-2"
```

## Packages

| Package | Use it for | Capabilities |
| --- | --- | --- |
| [Ichor](pkg/ichor) | Build a complete site plan from strings | None |
| [Fangs](pkg/fangs) | Read S-expressions and strict key-value records | None |
| [Epitaph](pkg/epitaph) | Separate YAML metadata from Markdown and keep source locations | None |
| [Gloss](pkg/gloss) | Render Markdown and collect links, headings and diagnostics | None |
| [Mirror](pkg/mirror) | Check URLs, local files, image paths and fragments offline | None |
| [Marrow](pkg/marrow) | Validate paths and dates, escape text and describe output files | None |
| [Daywalk](pkg/daywalk) | Load assets, stage a directory and restore a failed swap | `Fs` |

[Library examples](docs/libraries.md) · [Contributing and tests](CONTRIBUTING.md) · [Changes](CHANGELOG.md)

## License

[MIT](LICENSE). The generated Unicode tables in Gloss also carry the [Unicode License v3](pkg/gloss/UNICODE-LICENSE.txt).
