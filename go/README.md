# Go line by line

An interactive Go study book, built the same way as the [Python book](../python/README.md). On each page you predict what a short Go program does, run it one line at a time while a memory diagram (frames, slices and their backing arrays, maps and pointers) updates, then lift a flap for the explanation and earn a stamp.

15 chapters and 72 pages: types and zero values, control flow, functions and closures, pointers, arrays and slices, strings and runes, maps, structs, methods and your own types, interfaces, errors and panics, generics, goroutines and channels, files and JSON, and data structures.

Every diagram and every printed line comes from compiling the code with Go and stepping through it in the Delve debugger. The page replays what that run recorded, so nothing runs in your browser except the drawing.

## Files

| Path | What it is |
|---|---|
| `src/lessons.py` | All lesson content: chapters, code, questions, answers, explanations, per-line notes |
| `src/trace.py` | Compiles each snippet, steps through it with Delve over JSON-RPC, checks the answers, writes `lessons.json` |
| `../site/index.html` | The page, shared by all three books. `?lang=go` loads `go/lessons.json` and draws the diagrams as SVG. No libraries |
| `../site/go/lessons.json` | Built by `trace.py`. Not committed |
| `Dockerfile` | The pinned toolchain: Go 1.25.14, Delve 1.25.2, Python 3.11 |
| `../.github/workflows/check.yml` | Builds and checks all three books on every push |

## Build

Needs Docker. Go and Delve run inside the image, so nothing is installed on your machine.

```powershell
# from the repository root
docker build -t gostudybook go
docker run --rm -v "${PWD}:/book" -w /book/go gostudybook python3 src/trace.py ../site/go/lessons.json
```

The build prints each page's step count. It stops, and writes nothing, if:

- a page's marked answer doesn't match what the program printed (or what the compiler reported),
- a note is keyed to a line that never runs (usually a numbering mistake), or
- the value of any environment variable appears in the output.

While writing a chapter, `-e ONLY=<chapter id>` builds just that chapter and `-e KEEP=1` writes the file even when there are problems.

To view it, serve the `site` folder over http from the repository root, then open http://127.0.0.1:8765/?lang=go:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

## Add or change a lesson

1. Edit `src/lessons.py`. A page is `P(title, intro, code, question, choices, answer_index, why, notes, chk)`.
   - Write `func main()` and any types or functions. Leave out `package main` and the imports: `trace.py` adds them for the standard packages the code uses (`PKGS` in `trace.py`), then a `//line` directive so line numbers match what the page shows.
   - Write top-level functions in gofmt style: the closing `}` of `main` must be alone at the start of a line.
   - `notes` is keyed by line number. A string shows the first time that line runs; a list gives one note per run.
   - `chk` is `"last"` (default), `"first"`, `"all"` (lines joined with ` / `), or `"none"`.
   - Keep snippets under about 25 lines and 90 steps. Avoid output whose order depends on goroutine timing or map order.
2. Build and step through the page in the browser.
3. Push. The workflow builds again on GitHub and fails if anything is wrong.

## How the tracer draws things

- Numbers, bools and strings are drawn **inline** (strings can't change, as in the Python book).
- Arrays and structs are values: inline when nothing inside needs an arrow, otherwise a box labelled `(value)`.
- **Slices** show `len` and `cap` next to the name, and the arrow goes to the **backing array**. Two slices that share an array point at the same box, and a sub-slice says where it starts (`from [1]`). This makes append and aliasing visible.
- **Maps**, **pointers** and **channels** get arrows. Map keys are sorted so the picture is the same on every build.
- A pointer to a local variable is written `&x`. Errors show their message. Structs from other packages (`sync.WaitGroup`) are drawn as `sync.WaitGroup{…}`: their insides are not the lesson. **Addresses are never shown.**
- Only the main goroutine is followed. Library code is stepped over, so methods that `fmt` calls (such as `String()`) are not shown.
- Panics and deadlocks show the runtime's message, without the stack trace.
- Each page runs in its own temporary folder, so file lessons write real files.

## Why it is built this way

- **Delve, not an interpreter.** Go has no tracing hook. Stepping the real binary (built with `-gcflags=all=-N -l` so variables are not optimised away) shows exactly what Go does.
- **Backing arrays are read from memory.** Delve gives each slice's base address, so the tracer reads the whole array up to `cap` and links slices that share it. That is how the diagram can show `append` moving to a new array.
- **Docker.** Compiler messages, panic text and stepping depend on the exact Go and Delve versions. One pinned image makes the local build match CI.
- **Hosting:** see the [repository README](../README.md#hosting).

## License

MIT. See [LICENSE](../LICENSE).
