# Line by line study books

Interactive study books for **Python**, **Go** and **C**. On each page you predict what a short program does, run it one line at a time while a memory diagram updates, then lift a flap for the explanation and earn a stamp.

Every diagram and every printed line comes from really running the code: Python under `sys.settrace`, Go under the Delve debugger, C under gdb. The page replays what that run recorded, so nothing runs in your browser except the drawing.

| Book | Pages | Traced with | Details |
|---|---|---|---|
| Python | 30 chapters, 168 pages | `sys.settrace`, Python 3.12 | [python/README.md](python/README.md) |
| Go | 15 chapters, 72 pages | Delve, in Docker | [go/README.md](go/README.md) |
| C | 16 chapters, 66 pages | gcc and gdb, in Docker | [c/README.md](c/README.md) |

## Layout

| Path | What it is |
|---|---|
| `python/`, `go/`, `c/` | One book each: `src/lessons.py` (the content) and `src/trace.py` (runs every snippet, checks every answer). Go and C also have the `Dockerfile` for their toolchain |
| `site/index.html` | The one page for all books. With no `?lang=`, it shows a language picker. `?lang=go` loads `site/go/lessons.json` |
| `site/<lang>/lessons.json` | Built by that book's `trace.py`. Not committed: the source is the truth |
| `.github/workflows/check.yml` | Builds and checks all three books on every push: one job for Python, one each for Go and C |

## Build and view

Each book's README has its build command. From the repository root:

```powershell
cd python; python -I src/trace.py ../site/python/lessons.json; cd ..
```

```powershell
docker build -t gostudybook go; docker run --rm -v "${PWD}:/book" -w /book/go gostudybook python3 src/trace.py ../site/go/lessons.json
```

```powershell
docker build -t cstudybook c; docker run --rm -v "${PWD}:/book" -w /book/c cstudybook python3 src/trace.py ../site/c/lessons.json
```

Then serve the `site` folder and open http://127.0.0.1:8765/:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

## Hosting

The workflow only *checks*. Hosting is a manual copy into the website repository, which deploys every push to its `main`.

1. Build locally, or download the `site-python`, `site-go` and `site-c` artifacts from a green workflow run and merge their `site/` folders.
2. Copy the `site` folder into the website repository at `public/studybooks/`, then commit and push there.

```powershell
Copy-Item -Recurse -Force site\* ..\GooseNukemDotDev\public\studybooks\
```

The Python book used to live at `/pythonstudybook/`. That folder should hold only a redirect to `/studybooks/?lang=python`, so old links keep working.

**Options considered and not chosen:** the website's deploy workflow could build the books itself (automatic, but a broken lesson would block the whole site's deploy), or this workflow could push the built files to the website (automatic, but needs a write token stored as a secret).

**If you change this:** update this section and the website repo's README and DESIGN.md, which describe the same copy.

## History

The three books started as separate repositories (`pythonStudyBook`, `goStudyBook`, `cStudyBook`) and were combined here with their history, so `git log -- python/src/lessons.py` still shows every change.

## Contributing

Pull requests are turned off. Fork it and make it your own.

## License

MIT. See [LICENSE](LICENSE).
