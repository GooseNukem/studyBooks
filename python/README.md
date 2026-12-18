# Python line by line

An interactive Python study book. On each page you predict what a short snippet does, run it one line at a time while a memory diagram (call frames, names, and arrows to objects) updates, then lift a flap for the explanation and earn a stamp.

30 chapters and 168 pages: built-in types and their methods, names and copies, method gotchas, comprehensions, closures, scope, arguments, decorators, recursion, stacks and queues, linked lists, binary search trees, red-black trees, P vs NP, hash tables, tries, graphs, classes, object types and their methods, enums, errors, file handling, web requests, secrets, versioning, testing, OOP vs functional style, pattern matching, type hints and generators.

**Live copy:** https://goosenukem.dev/pythonstudybook/

Every diagram and every printed line comes from running the code in real Python. The page replays what that run recorded, so nothing runs in your browser except the drawing.

## Files

| Path | What it is |
|---|---|
| `src/lessons.py` | All lesson content: chapters, code, questions, answers, explanations, per-line notes |
| `src/trace.py` | Runs every snippet with `sys.settrace`, records names, objects and output after each line, and checks the answers |
| `site/index.html` | The page. It loads `lessons.json` and draws the diagrams as SVG. No libraries |
| `site/lessons.json` | Built by `trace.py`. Not committed: build it, or download it from a workflow run |
| `requirements.txt` | Pinned libraries for the Web requests chapter, so every build matches |
| `.github/workflows/check.yml` | Builds and checks the lessons on every push |

## Build

Needs Python 3.12. Other versions word some error messages differently and step through comprehensions differently, so answers can stop matching.

```powershell
python -m pip install -r requirements.txt
python -I src/trace.py site/lessons.json
```

The build prints each page's step count. It stops, and writes nothing, if:

- a page's marked answer doesn't match what Python printed, or
- the value of any environment variable on the machine appears in the output. Lessons use only fake secrets (`FAKE-token-123`), and the tracer never draws `os.environ`; this check makes sure nothing real slips through.

To view it, serve the `site` folder over http. Opened straight from disk, the browser blocks the page from loading `lessons.json`.

```powershell
python -m http.server 8765 --directory site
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

## Hosting (decision record)

**Current setup, chosen 2026-12-16:** the workflow only *checks*. Hosting is a manual copy.

1. A push to this repo runs `check.yml`: it builds `site/lessons.json` and fails on a wrong answer or a leak. The built `site/` folder is kept as a workflow artifact for 30 days.
2. To update the live copy, build locally (or download the `site` artifact from a green run), then copy `site/index.html` and `site/lessons.json` into the website repository at `public/pythonstudybook/`, commit and push. The website's own workflow deploys every push to its `main`.

```powershell
Copy-Item site\index.html, site\lessons.json ..\GooseNukemDotDev\public\pythonstudybook\
```

**Options considered and not chosen:**

- **The website builds the book:** the website's deploy workflow downloads this public repo and runs the build. Fully automatic and needs no secrets, but a broken lesson would block the whole site's deploy, and it means editing the Azure-generated workflow.
- **This repo pushes to the website:** this workflow commits the built files into the website repo. Fully automatic, but needs a GitHub token with write access to the website repo, stored as a secret.

**If you change this:** update this section, the `Copy-Item` line above, and the website repo's README (section 3.7) and DESIGN.md, which describe the same copy.

## Contributing

Pull requests are turned off. Fork it and make it your own.

## License

MIT. See [LICENSE](LICENSE).
