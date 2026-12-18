"""Compile each Go lesson, step through it with Delve, and record memory and output after every line.

Usage (inside the toolchain image, see README):  python3 src/trace.py site/lessons.json
Reads CHAPTERS from lessons.py. Fails loudly, and writes nothing, if a page's marked answer doesn't
match what the program printed (or what the compiler reported), if a note sits on a line that never
runs, or if the value of any environment variable appears in the output.

Drawing rules:
- Numbers, bools and strings sit inline in their frame (strings can't be changed, as in Python).
- Arrays and structs are values: inline when there is nothing inside to draw an arrow to.
- Pointers, slices, maps and channels refer to shared memory, so they get an arrow.
  A slice's name shows its len and cap; its arrow goes to the backing array it shares.
- A pointer to a local variable is written &name. Addresses are never shown.
"""
import json, os, re, socket, subprocess, sys, tempfile, textwrap, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from lessons import CHAPTERS  # noqa: E402

MAX_STEPS, MAX_ITEMS = 90, 10
CFG = {"FollowPointers": True, "MaxVariableRecurse": 3, "MaxStringLen": 64, "MaxArrayValues": 10, "MaxStructFields": -1}
# Packages a snippet may use without writing the import line: name used in code -> import path.
PKGS = {"fmt": "fmt", "strings": "strings", "strconv": "strconv", "errors": "errors", "sort": "sort", "os": "os",
        "math": "math", "sync": "sync", "time": "time", "unicode": "unicode", "utf8": "unicode/utf8", "bytes": "bytes",
        "io": "io", "bufio": "bufio", "slices": "slices", "maps": "maps", "json": "encoding/json", "filepath": "path/filepath",
        "atomic": "sync/atomic", "context": "context", "cmp": "cmp", "log": "log"}


def build_source(src):
    used = sorted(p for n, p in PKGS.items() if re.search(r"(?<![\w.])" + n + r"\.", src))
    imports = "".join(f'\t"{p}"\n' for p in used)
    return "package main\n\n" + (f"import (\n{imports})\n\n" if used else "") + "//line lesson.go:1\n" + src + "\n"


def short(t):
    return t.replace("go.shape.", "").replace("main.", "")


def fname(name):
    """main.(*Stack[...]).Push -> Push; main.main.func1 -> func1"""
    return re.sub(r"\[.*?\]", "", name).rsplit(".", 1)[-1]


class Delve:
    def __init__(self, d, exe):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        self.proc = subprocess.Popen(
            ["dlv", "exec", str(exe), "--headless", "--api-version=2", f"--listen=127.0.0.1:{port}", "--wd", str(d),
             "-r", f"stdout:{d}/out.txt", "-r", f"stderr:{d}/err.txt"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, cwd=d,
            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(d)})  # lesson code sees no build secrets
        for _ in range(100):
            try:
                self.sock = socket.create_connection(("127.0.0.1", port), timeout=30)
                break
            except OSError:
                time.sleep(0.05)
        else:
            self.proc.kill()
            self.proc.wait()
            raise RuntimeError("Delve did not start")
        self.f, self.n = self.sock.makefile("rw"), 0

    def call(self, method, arg):
        self.n += 1
        self.f.write(json.dumps({"method": "RPCServer." + method, "params": [arg], "id": self.n}) + "\n")
        self.f.flush()
        r = json.loads(self.f.readline())
        if r.get("error"):
            raise RuntimeError(f"{method}: {r['error']}")
        return r["result"]

    def close(self):
        try:
            self.call("Detach", {"Kill": True})
        except Exception:
            pass
        self.proc.kill()
        self.proc.wait()


class Tracer:
    def __init__(self, dlv, lines, notes, d):
        self.dlv, self.lines, self.notes, self.d = dlv, lines, {int(k): v for k, v in notes.items()}, d
        self.steps, self.prev, self.visits, self.labels, self.arrays = [], [{}, {}], {}, {}, []
        self.outpos = {"out.txt": 0, "err.txt": 0}
        self.state = None

    # ---------- reading memory ----------
    def lab(self, key):
        if key not in self.labels:
            self.labels[key] = f"o{len(self.labels) + 1}"
        return self.labels[key]

    def ev(self, frame, expr):
        try:
            return self.dlv.call("Eval", {"Scope": {"GoroutineID": 1, "Frame": frame}, "Expr": expr, "Cfg": CFG})["Variable"]
        except RuntimeError:
            return None

    def frames(self):
        locs = self.dlv.call("Stacktrace", {"Id": 1, "Depth": 60, "Full": False})["Locations"]  # main's goroutine
        out = []
        for i, l in enumerate(locs):
            if l.get("file", "").endswith("lesson.go"):
                out.append((i, l))
            if l["function"]["name"] == "main.main":
                break
        return list(reversed(out))

    def snapshot(self, upto):
        objs, stack, fs = {}, [], self.frames()
        plan = []
        g = [v for v in self.dlv.call("ListPackageVars", {"Filter": r"^main\.[^.]+$", "Cfg": CFG})["Variables"]]
        if g:
            plan.append(("global", None, [(v, short(v["name"])) for v in g]))
        for k, (fi, loc) in enumerate(fs):
            sc = {"GoroutineID": 1, "Frame": fi}
            args = self.dlv.call("ListFunctionArgs", {"Scope": sc, "Cfg": CFG})["Args"]
            locs = self.dlv.call("ListLocalVars", {"Scope": sc, "Cfg": CFG})["Variables"]
            lim = upto.get(k, 10 ** 6)
            vs = [v for v in args if not v["name"].startswith("~") and not v["flags"] & 16] + \
                 [v for v in locs if not v["flags"] & 2 and not v["name"].startswith("~") and v["DeclLine"] <= lim]
            name = fname(loc["function"]["name"])
            plan.append((name, fi, [(v, v["name"]) for v in vs]))
        for _, _, vs in plan:
            for v, n in vs:
                if v["addr"]:
                    stack.append((n, v["addr"], v))
        self.objs, self.stack, self.frame_now = objs, stack, 0
        out = []
        for name, fi, vs in plan:
            self.frame_now = fi or 0
            row = []
            for v, n in vs:
                x, sfx = self.val(v)
                row.append([n + sfx, x])
            out.append({"f": name, "v": row})
        return out, objs

    def load(self, v):
        """Delve stops loading nested values at a depth limit; fetch them again from their address."""
        if v.get("onlyAddr") or (v["kind"] in (25, 17) and v["len"] and not v["children"]):
            w = self.ev(self.frame_now, f"*(*{v['realType'] or v['type']})({v['addr']})")
            if w:
                return w
        return v

    def val(self, v):
        """(value, suffix for the name). value is a string, or {'r': label} for an arrow."""
        k, t = v["kind"], short(v["type"])
        if v.get("unreadable"):
            return "?", ""
        if k == 1 or 2 <= k <= 16:
            return v["value"], ""
        if k == 24:
            s = json.dumps(v["value"])
            return (s if len(s) <= 40 else s[:37] + '..."'), ""
        if k == 22:
            if v["value"] in ("0", ""):
                return "nil", ""
            addr = int(v["value"])
            for n, a, sv in self.stack:
                if a == addr and sv is not v:
                    return "&" + n, ""
            tgt = self.load(v["children"][0]) if v["children"] else None
            return {"r": self.obj_for(("ptr", addr), tgt, short(v["type"][1:]))}, ""
        if k == 23:
            return self.slice(v)
        if k == 21:
            if not v["base"]:
                return "nil", ""
            return {"r": self.map_obj(v)}, ""
        if k == 20:
            return self.iface(v), ""
        if k == 19:
            nm = v["value"] or ""
            if not nm:
                return "nil", ""
            nm = short(nm)
            return ("func literal" if re.search(r"\.func\d", nm) else "func " + nm), ""
        if k == 18:
            if v["value"] in ("0", "") and not v["base"]:
                return "nil", ""
            L = self.lab(("chan", v["value"] or v["base"]))
            hc = {c["name"]: c["value"] for c in self.load(v["children"][0])["children"]} if v["children"] else {}
            if not hc and v["children"]:
                hc = {c["name"]: c["value"] for c in v["children"]}
            q, size = hc.get("qcount", "?"), hc.get("dataqsiz", "?")
            self.objs.setdefault(L, {"kind": t, "items": [f"{q} queued" + (f" of {size}" if size not in ("0", "?") else ", no buffer")]})
            return {"r": L}, ""
        if k == 25 and "." in t.split("[")[0]:  # a struct from another package: its insides are not the lesson
            return t + "{…}", ""
        if k in (17, 25):
            v = self.load(v)
            items, keys = [], []
            for c in v["children"][:MAX_ITEMS]:
                x, sfx = self.val(c)
                items.append(x)
                keys.append(c["name"] + sfx)
            if k == 17 and len(v["children"]) > MAX_ITEMS:
                items.append("...")
            if not any(isinstance(x, dict) for x in items):
                body = ", ".join(f"{kk}: {x}" for kk, x in zip(keys, items)) if k == 25 else ", ".join(items)
                s = "{" + body + "}"
                return (s if len(s) <= 44 else s[:41] + "...}"), ""
            L = self.lab(("value", v["addr"], t))
            self.objs[L] = {"kind": t + " (value)", "items": items} | ({"keys": keys} if k == 25 else {})
            return {"r": L}, ""
        return v.get("value") or "?", ""

    def obj_for(self, key, v, kind):
        L = self.lab(key)
        if L in self.objs:
            return L
        e = self.objs[L] = {"kind": kind, "items": []}
        if v is None:
            e["items"] = ["?"]
            return L
        if v["kind"] == 25:
            v = self.load(v)
            e["keys"], e["items"] = [], []
            for c in v["children"][:MAX_ITEMS]:
                x, sfx = self.val(c)
                e["keys"].append(c["name"] + sfx)
                e["items"].append(x)
        else:
            e["items"] = [self.val(v)[0]]
        return L

    def slice(self, v):
        if not v["base"]:
            return "nil", ""
        n, cap, base = v["len"], v["cap"], v["base"]
        et = (v["realType"] or v["type"])[2:]
        for a in self.arrays:  # a slice of an array we already know: share it
            if a["start"] <= base < a["start"] + max(a["cap"], 1) * a["size"]:
                off = (base - a["start"]) // a["size"] if a["size"] else 0
                if base + cap * a["size"] <= a["start"] + a["cap"] * a["size"]:
                    self.array_obj(a)
                    return {"r": a["label"]}, f" (len {n}, cap {cap}" + (f", from [{off}])" if off else ")")
        arr = self.ev(self.frame_now, f"*(*[{cap}]{et})({base})")
        size = (arr["children"][1]["addr"] - arr["children"][0]["addr"]) if arr and len(arr["children"]) > 1 else 1
        a = {"start": base, "cap": cap, "size": size or 1, "et": et, "label": self.lab(("array", base, cap))}
        self.arrays.append(a)
        self.array_obj(a, arr)
        return {"r": a["label"]}, f" (len {n}, cap {cap})"

    def array_obj(self, a, arr=None):
        if a["label"] in self.objs:
            return
        arr = arr or self.ev(self.frame_now, f"*(*[{a['cap']}]{a['et']})({a['start']})")
        e = self.objs[a["label"]] = {"kind": f"backing array [{a['cap']}]{short(a['et'])}", "items": []}
        if arr is None:
            e["items"] = ["?"]
            return
        e["items"] = [self.val(c)[0] for c in arr["children"][:MAX_ITEMS]] + (["..."] if a["cap"] > MAX_ITEMS else [])

    def map_obj(self, v):
        L = self.lab(("map", v["base"]))
        if L in self.objs:
            return L
        e = self.objs[L] = {"kind": short(v["type"]), "items": [], "keys": []}
        ch = v["children"]
        pairs = sorted(((self.val(ch[i])[0], ch[i + 1]) for i in range(0, len(ch) - 1, 2)), key=lambda p: str(p[0]))
        for kx, vv in pairs[:MAX_ITEMS]:
            e["keys"].append(kx if isinstance(kx, str) else "?")
            e["items"].append(self.val(vv)[0])
        if v["len"] > MAX_ITEMS:
            e["items"].append("...")
            e["keys"].append("")
        if not pairs:
            e["items"], e.pop("keys")
        return L

    def message(self, v, depth=0):
        """The text of an error value: the first string field found inside it."""
        if v is None or depth > 4:
            return None
        if v["kind"] == 24:
            return v["value"]
        v = self.load(v) if v["kind"] in (25, 17) else v
        for c in v.get("children", []):
            m = self.message(c, depth + 1)
            if m is not None:
                return m
        return None

    def iface(self, v):
        c = v["children"][0] if v["children"] else None
        if c is None or c["kind"] == 0:
            return "nil"
        if v["type"] == "error" or "error" in c["type"]:
            m = self.message(c)
            if m is not None:
                return f'error("{m}")' if len(m) <= 30 else f'error("{m[:27]}...")'
        x, _ = self.val(c)
        if isinstance(x, dict):
            return x
        dyn = short(c["type"])
        return f"{dyn}{x}" if x.startswith("{") else f"{dyn}({x})"

    # ---------- stepping ----------
    def read_out(self):
        got = ""
        for f in ("out.txt", "err.txt"):
            try:
                with open(Path(self.d, f), "rb") as fh:
                    fh.seek(self.outpos[f])
                    b = fh.read()
            except OSError:
                continue
            self.outpos[f] += len(b)
            got += b.decode("utf-8", "replace")
        return got

    def record(self, line, upto, call=None, ret=None, err=None, snap=None):
        if snap is None and not self.alive():  # the program ended during this step: keep the last picture
            last = self.steps[-1] if self.steps else {"frames": [], "objs": {}}
            snap = (last["frames"], last["objs"])
        frames, objs = snap or self.snapshot(upto)
        ojs = {k: json.dumps(v, sort_keys=True) for k, v in objs.items()}
        vjs = {f"{i}:{f['f']}:{n}": json.dumps(v) for i, f in enumerate(frames) for n, v in f["v"]}
        hot = [k for k, s in ojs.items() if self.prev[0].get(k) != s] + ["v:" + k for k, s in vjs.items() if self.prev[1].get(k) != s]
        self.prev = [ojs, vjs]
        out = self.read_out()
        if call:
            note = f"Calls {call}(): a new frame opens for it."
        else:
            n = self.visits[line] = self.visits.get(line, 0) + 1
            note = self.notes.get(line, "")
            if isinstance(note, list):
                note = note[n - 1] if n - 1 < len(note) else ""
            elif n > 1:
                note = ""
            if ret is not None and not note:
                note = f"Returns {ret}. Its frame is gone." if ret else "Returns. Its frame is gone."
        st = {"ln": line, "frames": frames, "objs": objs, "hot": hot, "note": note}
        if err:
            out, _, rest = out.partition(err[0])
            st["raw"] = out + err[1] + "\n"
            st["out"] = (out.rstrip("\n") + "\n" + err[1]).strip("\n")
            st["err"] = True
        elif out:
            st["out"], st["raw"] = out.rstrip("\n"), out
        if call:
            st["call"] = call
        self.steps.append(st)
        if len(self.steps) > MAX_STEPS:
            raise RuntimeError("too many steps")

    def alive(self):
        return self.state is not None and not self.state.get("exited")

    def cmd(self, name):
        self.state = self.dlv.call("Command", {"name": name})["State"]
        return self.state

    def where(self):
        t = self.state.get("currentThread") or {}
        return t.get("file", ""), t.get("line", 0), (t.get("breakPoint") or {}).get("name", "")

    def crashed(self):
        return self.where()[2] in ("unrecovered-panic", "runtime-fatal-throw")

    def crash_text(self):
        """Let the program finish dying, then keep the first lines of the panic, not the stack trace."""
        for _ in range(3):
            if not self.alive():
                break
            try:
                self.cmd("continue")
            except RuntimeError:
                break
        time.sleep(0.1)
        err = Path(self.d, "err.txt").read_text(encoding="utf-8", errors="replace")
        start = min([i for i in (err.find("panic: "), err.find("fatal error: ")) if i >= 0], default=-1)
        if start < 0:
            return ("\x00", "The program crashed.")
        head = err[start:].split("\n\n", 1)[0].strip()
        head = "\n".join(l for l in head.split("\n") if not l.startswith(("goroutine ", "\t")) and "0x" not in l)
        return (err[start:start + 20], head + " [the program crashed]")

    def settle(self, here):
        """Step until we stop at the start of a line in lesson.go."""
        fin = False
        for _ in range(60):
            if not self.alive() or self.crashed():
                return
            f, line, _ = self.where()
            if not f.endswith("lesson.go"):
                self.cmd("stepOut")
                fin = True
                continue
            if fin and line == here:
                fin = False
                self.cmd("step")
                continue
            return

    def run(self):
        self.dlv.call("CreateBreakpoint", {"Breakpoint": {"functionName": "main.main"}})
        self.cmd("continue")
        main_end = self.func_end("main")
        f, line, _ = self.where()
        while line == self.func_line("main"):
            self.cmd("step")
            f, line, _ = self.where()
        pend = [line]
        while True:
            depth, here = len(pend), pend[-1]
            if depth == 1 and here == main_end:
                return self.finish()
            if depth == 1 and self.lines[here - 1].strip() == "return":
                self.record(here, {0: here})
                return self.finish()
            text = self.lines[here - 1].strip() if 0 < here <= len(self.lines) else ""
            retv = None
            if text.startswith("return ") and "(" not in text and "," not in text:  # Delve can't report it after a step
                w = self.ev(self.frames()[-1][0], text[7:])
                if w is not None:
                    keep, self.objs = self.objs, {}  # don't touch the objects of the step already recorded
                    x = self.val(w)[0]
                    self.objs = keep
                    retv = x if isinstance(x, str) else "a reference"
            self.cmd("next" if text.startswith("go ") else "step")  # stay on main's goroutine
            self.settle(here)
            done = {i: l - 1 for i, l in enumerate(pend)}
            if self.alive() and self.crashed():
                snap = self.snapshot(done | {depth - 1: here})  # memory at the moment of the panic
                self.record(here, None, err=self.crash_text(), snap=snap)
                return
            if not self.alive():  # exited early, e.g. os.Exit
                self.record(here, None)
                return
            fs = self.frames()
            _, line, _ = self.where()
            if len(fs) > depth:
                self.record(here, done | {depth: 0}, call=fname(fs[-1][1]["function"]["name"]))
                pend.append(line)
            elif len(fs) < depth:
                ret = retv or ""
                pend.pop()
                self.record(here, {i: l - 1 for i, l in enumerate(pend)}, ret=ret)
                if line != pend[-1]:  # the caller's line had nothing left to do
                    self.record(pend[-1], {i: l - 1 for i, l in enumerate(pend)} | {len(pend) - 1: pend[-1]})
                    pend[-1] = line
            else:
                self.record(here, done | {depth - 1: here})
                pend[-1] = line

    def finish(self):
        """main is done: let deferred calls and the runtime finish, and keep what they print."""
        for _ in range(5):
            if not self.alive():
                break
            try:
                self.cmd("continue")
            except RuntimeError:
                break
        time.sleep(0.1)
        out = self.read_out()
        if out and self.steps:
            st = self.steps[-1]
            st["raw"] = st.get("raw", "") + out
            st["out"] = (st.get("out", "") + "\n" + out.rstrip("\n")).strip("\n")

    def func_line(self, name):
        for i, l in enumerate(self.lines, 1):
            if re.match(r"func\s+" + name + r"\s*\(", l):
                return i
        return -1

    def func_end(self, name):
        start = self.func_line(name)
        for i in range(start, len(self.lines)):
            if self.lines[i] == "}":
                return i + 1
        return -1


def compile_error(text):
    for ln in text.splitlines():
        m = re.match(r".*lesson\.go:(\d+)(?::\d+)?: (.*)", ln)
        if m:
            return [{"ln": int(m.group(1)), "frames": [], "objs": {}, "hot": [],
                     "note": "The compiler refuses to build the program, so nothing runs.",
                     "out": m.group(2), "raw": m.group(2), "err": True}]
    raise RuntimeError("go build failed without a lesson.go error:\n" + text)


def trace_page(src, notes):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "lesson.go").write_text(build_source(src), encoding="utf-8")
        r = subprocess.run(["go", "build", "-gcflags=all=-N -l", "-o", "bin", "lesson.go"],
                           capture_output=True, text=True, cwd=d, timeout=120)
        if r.returncode:
            return compile_error(r.stderr)
        dlv = Delve(d, Path(d, "bin"))
        try:
            t = Tracer(dlv, src.split("\n"), notes, d)
            t.run()
            return t.steps
        finally:
            dlv.close()


def main(out_path):
    book, problems = [], []
    only = os.environ.get("ONLY")
    for ch in CHAPTERS:
        if only and ch["id"] != only:
            continue
        pages = []
        for p in ch["pages"]:
            src = textwrap.dedent(p["code"]).strip("\n")
            try:
                steps = trace_page(src, p.get("notes", {}))
            except Exception as e:
                problems.append(f"{ch['id']} / {p['t']}: tracer failed: {type(e).__name__}: {e}")
                continue
            ran = {s["ln"] for s in steps}
            dead = sorted(int(k) for k in p.get("notes", {}) if int(k) not in ran)
            if dead and not steps[-1].get("err"):
                problems.append(f"{ch['id']} / {p['t']}: notes on lines that never run: {dead}")
            outs = [o for o in "".join(s.pop("raw", "") for s in steps).split("\n") if o.strip() != ""]
            mode, want = p.get("chk", "last"), p["ch"][p["ans"]]
            got = ({"last": outs[-1] if outs else "", "first": outs[0] if outs else "", "all": " / ".join(outs)}.get(mode) or "").rstrip()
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
