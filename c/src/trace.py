"""Compile each C lesson, step through it in gdb, and record memory and output after every line.

Usage (inside the toolchain image, see README):  python3 src/trace.py site/lessons.json
Reads CHAPTERS from lessons.py. Fails loudly, and writes nothing, if a page's marked answer doesn't
match what the program actually printed (or what gcc reported), or if the value of any environment
variable appears in the output.
"""
import json, os, re, subprocess, sys, tempfile, textwrap
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from lessons import CHAPTERS  # noqa: E402

CFLAGS = ["-g", "-O0", "-std=c17", "-Wall", "-Wextra", "-fno-stack-protector", "-include", str(HERE / "tb.h")]


def compile_error(src_path, text):
    """First error (or warning turned error) from gcc, as one step the page can show."""
    for ln in text.splitlines():
        m = re.match(r".*lesson\.c:(\d+):\d+: (error|warning): (.*)", ln)
        if m and m.group(2) == "error":
            msg = re.sub(r"\s*\[-W[^\]]+\]$", "", m.group(3)).replace("\u2018", "'").replace("\u2019", "'")
            return [{"ln": int(m.group(1)), "frames": [], "objs": {}, "hot": [],
                     "note": "gcc refuses to build the program, so nothing runs.", "out": "error: " + msg, "raw": "error: " + msg, "err": True}]
    raise RuntimeError("gcc failed without a lesson.c error:\n" + text)


def trace_page(src, notes, werror=False):
    with tempfile.TemporaryDirectory() as d:
        c, exe = Path(d, "lesson.c"), Path(d, "a.out")
        c.write_text(src + "\n", encoding="utf-8")
        r = subprocess.run(["gcc", *CFLAGS, *(["-Werror"] if werror else []), str(c), "-o", str(exe)],
                           capture_output=True, text=True, cwd=d, timeout=60)
        if r.returncode:
            return compile_error(c, r.stderr)
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": d, "TB_SRC": str(c), "TB_NOTES": json.dumps(notes), "TB_OUT": str(Path(d, "out.txt")),
                            "TB_JSON": str(Path(d, "steps.json"))}
        subprocess.run(["gdb", "-q", "-batch", "-nx", "-x", str(HERE / "gdbtrace.py"), str(exe)],
                       capture_output=True, text=True, cwd=d, env=env, timeout=60, stdin=subprocess.DEVNULL)
        res = json.loads(Path(d, "steps.json").read_text(encoding="utf-8"))
        if "error" in res:
            raise RuntimeError(res["error"])
        return res["steps"]


def main(out_path):
    book, problems = [], []
    only = os.environ.get("ONLY")  # build one chapter while writing it
    for ch in CHAPTERS:
        if only and ch["id"] != only:
            continue
        pages = []
        for p in ch["pages"]:
            src = textwrap.dedent(p["code"]).strip("\n")
            try:
                steps = trace_page(src, p.get("notes", {}), p.get("werror", False))
            except Exception as e:
                problems.append(f"{ch['id']} / {p['t']}: tracer failed: {e}")
                continue
            ran = {s["ln"] for s in steps}
            dead = sorted(int(k) for k in p.get("notes", {}) if int(k) not in ran)
            if dead and not steps[-1].get("err"):
                problems.append(f"{ch['id']} / {p['t']}: notes on lines that never run: {dead}")
            outs = [o for o in "".join(s.pop("raw", "") for s in steps).split("\n") if o.strip() != ""]
            mode, want = p.get("chk", "last"), p["ch"][p["ans"]]
            got = {"last": outs[-1] if outs else "", "first": outs[0] if outs else "", "all": " / ".join(outs)}.get(mode)
            got = (got or "").rstrip()
            if mode != "none" and not (got == want or got.startswith(want)):
                problems.append(f"{ch['id']} / {p['t']}: answer {want!r} but the program printed {got!r}")
            pages.append({k: p[k] for k in ("t", "intro", "q", "ch", "ans", "why")} | {"code": src.split("\n"), "steps": steps})
            print(f"{ch['id']:<14} {len(steps):>3} steps  {p['t']}", flush=True)
        book.append({k: ch[k] for k in ("id", "t", "blurb", "notes")} | {"new": ch.get("new", False), "pages": pages})
    if problems:
        print("\nPROBLEMS:\n" + "\n".join(problems))
        if not os.environ.get("KEEP"):  # KEEP=1 writes the file anyway, to look at while fixing
            sys.exit(1)
    text = json.dumps(book, separators=(",", ":"))
    plain = json.dumps(book, separators=(",", ":"), ensure_ascii=False)  # unescaped, so odd values still match
    leaked = sorted(k for k, v in os.environ.items() if len(v) >= 6 and (v in text or v in plain)
                    and k not in ("ONLY", "KEEP", "HOME", "PWD", "SHLVL", "TERM", "LANG", "HOSTNAME"))
    leaked += [f"pattern {m.group(0)!r}" for m in re.finditer(r"0x[0-9a-fA-F]{6,}|/tmp/tmp|/book/|/root/", plain)][:3]
    host = os.environ.get("HOSTNAME", "")
    if len(host) >= 8 and host in plain:
        leaked.append("HOSTNAME")
    if leaked:
        print("\nENVIRONMENT VALUES FOUND IN OUTPUT (not written): " + ", ".join(leaked))
        sys.exit(1)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)  # site/<lang>/ is not in git
    Path(out_path).write_text(text, encoding="utf-8")
    print(f"\nwrote {out_path}: {len(book)} chapters, {sum(len(c['pages']) for c in book)} pages, "
          f"{Path(out_path).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1])
