# Slides

Lecture slides for *Introduction to Operating Systems*, written in
[Typst](https://typst.app) using the
[diatypst](https://typst.app/universe/package/diatypst) theme and
[polylux](https://typst.app/universe/package/polylux) for animations.

Each deck compiles to a PDF in `build/`, which gets copied into the website
(`website/static/slides/`) — see the [top-level README](../README.md).

## Requirements

- **Typst CLI** — `brew install typst`, `cargo install --locked typst-cli`
  or `sudo snap install typst`
- **polylux2pdfpc** — extracts the speaker notes into a `.pdfpc` file:
  `cargo install --git https://github.com/polylux-typ/polylux/ --branch release`
- **GNU Make**
- Optional: [pdfpc](https://pdfpc.github.io) to present with speaker notes.
- Internet access on the first build: Typst downloads `@preview/diatypst:0.9.3`
  and `@preview/polylux:0.4.0` and caches them.
- The `DejaVu Sans Mono` font (used by AI prompt boxes). Typst falls back to
  another font if it's missing.

## Building

```bash
make                  # build every deck into build/
make 01_intro         # build a single deck
make watch_01_intro   # rebuild a deck on every save (typst watch)
make clean            # remove build/
```

Each deck `src/<deck>/main.typ` becomes `build/iso_<deck>.pdf` plus
`build/iso_<deck>.pdfpc` (speaker notes), e.g. `src/01_intro` →
`build/iso_01_intro.pdf`. Under the hood:

```bash
typst compile --root . src/<deck>/main.typ build/iso_<deck>.pdf
polylux2pdfpc --root . src/<deck>/main.typ
mv src/<deck>/main.pdfpc build/iso_<deck>.pdfpc
```

`--root .` makes absolute imports like `/src/slides.typ` resolve relative to
this folder, so always run `make` (or `typst`) from `slides/`.

To present with speaker notes, open the PDF with pdfpc; it picks up the
`.pdfpc` file next to it automatically:

```bash
pdfpc build/iso_01_intro.pdf
```

To publish the PDFs on the website locally:

```bash
make && mkdir -p ../website/static/slides && cp build/*.pdf ../website/static/slides/
```

## Layout

```
slides/
├── Makefile
└── src/
    ├── slides.typ      # course template: uso_slides (theme, colors, authors, footer)
    ├── polylux.typ     # re-exports polylux (#only, #uncover, #toolbox, ...)
    ├── terminal.typ    # ```terminal blocks: shell highlighting + #reveal-terminal
    ├── ai-prompt.typ   # #ai-prompt and #ai-prompt-overlay boxes
    ├── highlight.typ   # #highlight-code: step-by-step line highlighting
    ├── kbd.typ         # #kbd: keyboard keys (like <kbd> in Docusaurus)
    ├── shell.typ       # drawings shared by 06 and 07 (word chips, exit codes, debug-run, ...)
    ├── files.typ       # files on the slides: code-file, debug-code, tok (07, 10)
    ├── 01_intro/       # one folder per lecture
    └── 02_file_management/
        ├── main.typ    # deck entry point
        ├── *.typ       # sections pulled in with #include
        └── img/        # images for this deck
```

Every sub-folder of `src/` is treated as a deck, so keep only lecture folders
there.

`shell.typ` is not re-exported by `slides.typ`: its short names (`w`, `label`,
`arrow`, ...) would clash with the helpers of other decks. The shell decks
import it from their `common.typ` with `#import "/src/shell.typ": *`.

`files.typ` is not re-exported either; a deck imports the helpers it needs:
`#import "/src/files.typ": code-file, debug-code, tok`.

## Adding a lecture

1. Create `src/NN_topic/main.typ`:

   ```typst
   #import "/src/slides.typ": *

   #show: uso_slides.with(title: "NN. Topic")

   #slide[
     == First slide
     Some content
   ]

   #include "section.typ"   // optional: split long decks into files
   ```

   `uso_slides` also takes `date:` (defaults to today).

2. Run `make NN_topic` (the Makefile picks up new folders automatically).
3. Link `/slides/iso_NN_topic.pdf` from the matching page in
   `website/docs/lectures/`.

## Writing slides

Everything below is available after `#import "/src/slides.typ": *`.

**Slides and headings** — `#slide[ == Title ... ]`. Level-2 headings are
numbered and drive the dot-section progress indicator.

**Animations (polylux)**

```typst
#only(2)[shown only on step 2]
#uncover("2-")[appears from step 2 on, reserves space before]
#toolbox.side-by-side(columns: (2fr, 3fr), gutter: 1.5em)[left][right]
```

**Terminal sessions** — use a `terminal` fenced block. Lines starting with
`$ ` are commands (prompt + syntax highlighting), a trailing `\` continues a
command on the next line, everything else is shown as output. The lines are
always aligned left, even inside `#align(center)[...]`.

````typst
```terminal
$ ls -la /tmp
total 0
$ echo "hello" | wc -c
6
```
````

To reveal it line by line, wrap it in `#reveal-terminal` (same arguments as
polylux's `#reveal-code`, which does not work with terminal blocks):

````typst
#reveal-terminal(lines: (1, 3))[```terminal
$ ls -la /tmp
total 0
$ echo "hello" | wc -c
6
```]
````

`#terminal("$ ls\nfile.txt")` builds the same block from a string.

**Commands in the text** — add `#show: shell-commands` once in `main.typ`,
after the template: inline code that starts with a known program
(`` `grep -q kiwi` ``, `` `sort | uniq -c` ``, `` `./app` ``) gets the terminal
colors. The programs are in `shell-programs` (`src/terminal.typ`); a deck adds
its own with `#show: shell-commands.with(extra: ("cargo",))`. Inline code with
a language (```` ```bash $PATH``` ````) is not changed.

**Highlighting lines** — `#highlight-code` walks through an existing listing
(a directory tree, a man page, ...) step by step: every step shows the whole
block, only the listed lines keep their normal look and the rest are grayed
out (nothing is hidden, unlike `#reveal-code`). Each entry of the steps array
is one subslide, either `"all"` or an array of line numbers; `lines-range(a, b)`
builds `a..b` inclusive.

````typst
#highlight-code(("all", (1,), lines-range(2, 3), "all"))[```rust
fn read(block: usize) -> [u8; 512];
fn write(block: usize, data: [u8; 512]);
```]
````

`start:` delays the first step and `offset:` shifts the block's line numbers,
so a long listing can be split into columns while the steps keep using the
line numbers of the whole listing.

**Files** — every file shown on a slide gets a frame with its name in a
gray title bar: `#code-file("hello.c")[```c ...```]`. To walk through a
file like in a debugger (line numbers, an arrow and a bar on the current
lines), use `#debug-code(steps)[```ini ...```]` with one array of line
numbers per step (`name:` sets the title bar). Both come from `files.typ`.

**Keyboard keys** — `#kbd("q")` draws a key cap, the same look as `<kbd>`
on the website (Docusaurus); combine keys with `+`, e.g.
`#kbd("Ctrl") + #kbd("C")`.

**AI prompts** — a boxed prompt students can copy into an AI assistant:

```typst
#ai-prompt[Explain what a process is in one paragraph.]
#ai-prompt(title: "Prompt idea")[...]

// drawn on top of the slide; put it last in the #slide body
#only(2)[#ai-prompt-overlay(at: bottom + right, width: 45%)[...]]
```

## Changing the theme

Edit `uso_slides` in `src/slides.typ` — course title, authors, colors,
aspect ratio and footer are set there and apply to every deck.
