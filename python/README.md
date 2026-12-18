# Python line by line

An interactive Python study book. On each page you predict what a short snippet does, run it one line at a time while a memory diagram (call frames, names, and arrows to objects) updates, then lift a flap for the explanation and earn a stamp.

30 chapters and 168 pages: built-in types and their methods, names and copies, method gotchas, comprehensions, closures, scope, arguments, decorators, recursion, stacks and queues, linked lists, binary search trees, red-black trees, P vs NP, hash tables, tries, graphs, classes, object types and their methods, enums, errors, file handling, web requests, secrets, versioning, testing, OOP vs functional style, pattern matching, type hints and generators.

Every diagram and every printed line comes from running the code in real Python. The page replays what that run recorded, so nothing runs in your browser except the drawing.

## Files

| Path | What it is |
|---|---|
| `src/lessons.py` | All lesson content: chapters, code, questions, answers, explanations, per-line notes |
| `src/trace.py` | Runs every snippet with `sys.settrace`, records names, objects and output after each line, and checks the answers |
| `../site/index.html` | The page, shared by all three books. `?lang=python` loads `python/lessons.json` and draws the diagrams as SVG. No libraries |
| `../site/python/lessons.json` | Built by `trace.py`. Not committed: build it, or download it from a workflow run |
| `requirements.txt` | Pinned libraries for the Web requests chapter, so every build matches |
| `../.github/workflows/check.yml` | Builds and checks all three books on every push |

## Build

Needs Python 3.12. Other versions word some error messages differently and step through comprehensions differently, so answers can stop matching.

```powershell
# from the python folder
python -m pip install -r requirements.txt
python -I src/trace.py ../site/python/lessons.json
```

The build prints each page's step count. It stops, and writes nothing, if:

- a page's marked answer doesn't match what Python printed, or
- the value of any environment variable on the machine appears in the output. Lessons use only fake secrets (`FAKE-token-123`), and the tracer never draws `os.environ`; this check makes sure nothing real slips through.

To view it, serve the `site` folder over http. Opened straight from disk, the browser blocks the page from loading `lessons.json`.

From the repository root, then open http://127.0.0.1:8765/?lang=python:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

## Add or change a lesson

1. Edit `src/lessons.py`. A page is `P(title, intro, code, question, choices, answer_index, why, notes, chk)`.
   - `notes` is keyed by line number. A string shows the first time that line runs; a list gives one note per run.
   - `chk` says how the answer is checked against real output: `"last"` (last printed line, default), `"first"`, `"all"` (lines joined with ` / `), or `"none"` for questions that aren't about output.
   - Keep snippets under about 15 lines and 90 steps (the tracer stops past that).
2. Build (see above) and step through the page in the browser.
3. Push. The workflow builds again on GitHub and fails if anything is wrong.

## How the tracer draws things

- Lambdas, generator expressions and class bodies run but aren't stepped through, so a one-liner stays one step.
- Imported modules and library functions are hidden; only names the snippet defines are drawn.
- Small immutable values (ints, strings, None) are drawn inline; everything else gets an arrow.
- File objects show their state, mode and name. `requests` objects, `urllib3` `Retry` and `unittest.mock` mocks show a few key fields; headers show names only, never values.
- Each page runs in its own temporary folder, so file lessons write real files and leave nothing behind.
- Web lessons never send a request: they use `prepare()`, hand-built `Response` objects and raised exceptions.
- Stamps (progress) are saved in the browser's local storage, per site and per device.

## Hosting

See the [repository README](../README.md#hosting).

## License

MIT. See [LICENSE](../LICENSE).
