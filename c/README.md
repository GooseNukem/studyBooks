# C line by line

An interactive C study book, built the same way as the [Python book](../python/README.md). On each page you predict what a short C program does, run it one line at a time while a memory diagram (stack frames, heap blocks and pointers) updates, then lift a flap for the explanation and earn a stamp.

16 chapters and 66 pages: types and printf, control flow, functions and the stack, pointers, arrays, strings, structs, malloc and free, linked lists, function pointers, types and the functions that work on them, enums and unions, error handling, files, macros and other gotchas, and data structures.

Every diagram and every printed line comes from compiling the code with gcc and stepping through it in gdb. Crashes are real too: a segfault or a double free is what the program actually did. The page replays what that run recorded, so nothing runs in your browser except the drawing.

## Files

| Path | What it is |
|---|---|
| `src/lessons.py` | All lesson content: chapters, code, questions, answers, explanations, per-line notes |
| `src/trace.py` | Compiles each snippet, runs it under gdb, checks the answers, writes `lessons.json` |
| `src/gdbtrace.py` | Runs inside gdb: steps one line at a time and records frames, heap and output |
| `src/tb.h` | Force-included in every snippet: the usual `#include`s, a malloc/free tracker, unbuffered stdout |
| `../site/index.html` | The page, shared by all three books. `?lang=c` loads `c/lessons.json` and draws the diagrams as SVG. No libraries |
| `../site/c/lessons.json` | Built by `trace.py`. Not committed |
| `Dockerfile` | The pinned toolchain: Debian bookworm, gcc 12, gdb 13, Python 3.11 |
| `../.github/workflows/check.yml` | Builds and checks all three books on every push |

## Build

Needs Docker. gcc and gdb run inside the image, so nothing is installed on your machine, and the output is the same on Windows, Linux and in CI.

```powershell
# from the repository root
docker build -t cstudybook c
docker run --rm -v "${PWD}:/book" -w /book/c cstudybook python3 src/trace.py ../site/c/lessons.json
```

The build prints each page's step count. It stops, and writes nothing, if:

- a page's marked answer doesn't match what the program printed (or what gcc reported),
- a note is keyed to a line that never runs (usually a numbering mistake), or
- the value of any environment variable appears in the output.

While writing a chapter, `-e ONLY=<chapter id>` builds just that chapter and `-e KEEP=1` writes the file even when there are problems.

To view it, serve the `site` folder over http from the repository root, then open http://127.0.0.1:8765/?lang=c:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

## Add or change a lesson

1. Edit `src/lessons.py`. A page is `P(title, intro, code, question, choices, answer_index, why, notes, chk, werror)`.
   - Write a whole program with `int main(void)`. Leave out the `#include` lines: `tb.h` adds the common headers.
   - `notes` is keyed by line number. A string shows the first time that line runs; a list gives one note per run.
   - `chk` is `"last"` (last printed line, default), `"first"`, `"all"` (lines joined with ` / `), or `"none"`.
   - `werror=True` turns warnings into errors, for pages about what the compiler refuses.
   - Keep snippets under about 20 lines and 90 steps.
2. Build and step through the page in the browser.
3. Push. The workflow builds again on GitHub and fails if anything is wrong.

## How the tracer draws things

- Scalars, and arrays and structs with nothing inside that needs an arrow, are drawn **inline** in their frame, because that is where they live. A stack struct holding a heap pointer becomes a box labelled `(stack)`.
- **Heap blocks** come from the malloc tracker in `tb.h`, so the diagram knows each block's size and whether it is live, **freed** or **leaked** (live, but nothing points at it).
- A pointer to a variable on the stack is written `&x` (or `&nums[2]`). A `char *` to a string literal points at a `string literal (read-only)` box. **Addresses are never shown.**
- A variable appears once the line that declares it has run, so you don't see garbage before a declaration.
- Library code (printf, qsort) is stepped over, so callbacks called from inside it are not shown.
- Each page runs in its own temporary folder, so file lessons write real files.

## Why it is built this way

- **gdb, not an interpreter.** C has no tracing hook like Python's `sys.settrace`. Stepping the real binary in gdb shows what C really does, undefined behaviour and crashes included.
- **A malloc tracker instead of reading the allocator.** gdb can't tell where a heap block ends. Wrapping `malloc`/`free` with macros in a force-included header gives exact sizes and the freed/leaked state, without changing the snippet's line numbers.
- **Docker.** gcc's warnings, glibc's error messages and the stepping all depend on the exact versions. One pinned image makes the local build match CI.
- **Hosting:** see the [repository README](../README.md#hosting).

## License

MIT. See [LICENSE](../LICENSE).
