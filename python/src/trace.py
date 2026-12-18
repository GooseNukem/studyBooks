"""Run each lesson snippet for real and record names, objects and output after every line.

Usage: python -I trace.py OUT.json
Reads CHAPTERS from lessons.py (same folder). Fails loudly, and writes nothing, if a page's
marked answer doesn't match what Python actually printed, or if the value of any
environment variable on this machine appears in the output.
"""
import enum, inspect, io, json, os, sys, tempfile, textwrap, types, functools
from pathlib import Path, PurePath

sys.path.insert(0, str(Path(__file__).parent))
from lessons import CHAPTERS  # noqa: E402

PRIM = (int, float, bool, type(None), str, bytes, complex, range)
MAX_STEPS = 90
MAX_ITEMS = 10
# Fields worth drawing for requests/urllib objects (their repr says almost nothing).
WEB_FIELDS = {
    "Request": ["url", "params"],
    "PreparedRequest": ["url", "body", "headers"],
    "Response": ["status_code", "ok"],
    "Session": ["headers"],
    "Retry": ["total", "status_forcelist", "allowed_methods"],
    "Mock": ["called", "call_count", "call_args"],
    "MagicMock": ["called", "call_count", "call_args"],
}


def trace_page(src, notes):
    mod = types.ModuleType("__lesson__")
    sys.modules["__lesson__"] = mod
    g = mod.__dict__
    labels, keep, steps, pend, visits, raising = {}, [], [], {}, {}, set()
    buf = io.StringIO()
    outpos = [0]
    prev = [{}, {}]  # objs json, vars json

    def lab(o):
        k = id(o)
        if k not in labels:
            labels[k] = f"o{len(labels) + 1}"
            keep.append(o)  # keep alive so ids are never reused mid-trace
        return labels[k]

    def mine_func(o):
        return isinstance(o, types.FunctionType) and o.__code__.co_filename == "<lesson>"

    def mine_type(o):
        return isinstance(o, type) and getattr(o, "__module__", None) == "__lesson__"

    def visible(name, v):
        if name.startswith("_") or name.startswith("."):
            return False
        if isinstance(v, types.ModuleType):
            return False
        if isinstance(v, type(os.environ)):
            return False  # never draw the real environment: it can hold real secrets
        if isinstance(v, (types.FunctionType, types.BuiltinFunctionType, type)) and not (mine_func(v) or mine_type(v)):
            return False
        if hasattr(v, "__wrapped__") and not mine_func(getattr(v, "__wrapped__", None)) and not mine_func(v):
            return False
        return True

    def val(v, objs):
        if isinstance(v, enum.Enum):
            return f"{type(v).__name__}.{v.name}"
        if isinstance(v, PurePath):
            return f"Path('{v.as_posix()}')"  # same on Windows and Linux
        if isinstance(v, BaseException):
            return f"{type(v).__name__}({str(v)!r})"
        if mine_type(v) and not issubclass(v, enum.Enum) and not any(
                not n.startswith("_") and not isinstance(x, (types.FunctionType, classmethod, staticmethod, property))
                for n, x in vars(v).items()):
            return f"class {v.__name__}"  # nothing worth drawing: show it inline
        if isinstance(v, PRIM):
            r = repr(v)
            return r if len(r) <= 28 else r[:25] + "..."
        return {"r": enc(v, objs)}

    def enc(o, objs):
        L = lab(o)
        if L in objs:
            return L
        e = objs[L] = {}
        items, keys = [], None
        if isinstance(o, dict):
            kind = type(o).__name__
            ks = list(o.keys())[:MAX_ITEMS]
            keys = [repr(k) for k in ks]
            items = [val(o[k], objs) for k in ks]
        elif isinstance(o, (list, tuple, set, frozenset)) or type(o).__name__ == "deque":
            kind = type(o).__name__
            seq = sorted(o, key=repr) if isinstance(o, (set, frozenset)) else list(o)  # sets: stable order for display
            items = [val(x, objs) for x in seq[:MAX_ITEMS]] + (["..."] if len(seq) > MAX_ITEMS else [])
            if not isinstance(o, (list, tuple)) and kind != "deque":
                keys = []
        elif mine_func(o):
            c = o.__code__
            kind = "lambda" if o.__name__ == "<lambda>" else f"function {o.__name__}"
            keys = []
            params = c.co_varnames[: c.co_argcount]
            for p, d in zip(params[len(params) - len(o.__defaults__ or ()):], o.__defaults__ or ()):
                keys.append(p + "="); items.append(val(d, objs))
            for n, cell in zip(c.co_freevars, o.__closure__ or ()):
                try:
                    keys.append(n); items.append(val(cell.cell_contents, objs))
                except ValueError:
                    items.append("unset")
            for n, v in vars(o).items():
                if not n.startswith("_"):
                    keys.append("." + n); items.append(val(v, objs))
            if not items:
                items, keys = ["(" + ", ".join(params) + ")"], None
        elif hasattr(o, "cache_info") and mine_func(getattr(o, "__wrapped__", None)):
            ci = o.cache_info()
            kind = f"lru_cache {o.__wrapped__.__name__}"
            items, keys = [ci.hits, ci.misses, ci.currsize], ["hits", "misses", "cached"]
        elif callable(o) and mine_func(getattr(o, "__wrapped__", None)):
            kind = "wrapper"
            items, keys = [val(o.__wrapped__, objs)], ["wraps"]
        elif isinstance(o, functools.partial):
            kind = "partial"
            items = [val(o.func, objs)] + [val(a, objs) for a in o.args] + [val(v, objs) for v in o.keywords.values()]
            keys = ["func"] + [f"arg{i}" for i in range(len(o.args))] + [k + "=" for k in o.keywords]
        elif mine_type(o):
            kind = f"class {o.__name__}"
            if issubclass(o, enum.Enum):
                items = [f"{n}={m.value!r}" for n, m in o.__members__.items()]
            else:
                keys = []
                for n, v in vars(o).items():
                    if n.startswith("_"):
                        continue
                    keys.append(n)
                    items.append("method" if isinstance(v, (types.FunctionType, classmethod, staticmethod, property))
                                 else "field" if type(v).__name__ == "_tuplegetter" else val(v, objs))  # namedtuple fields
                if not items:
                    items, keys = ["no class attributes"], None
        elif inspect.isgenerator(o):
            kind = "generator"
            st = inspect.getgeneratorstate(o).replace("GEN_", "").lower()
            items = [st + (f", line {o.gi_frame.f_lineno}" if o.gi_frame and st == "suspended" else "")]
        elif getattr(type(o), "__module__", None) == "__lesson__":
            kind = f"{type(o).__name__} object"
            d = vars(o) if hasattr(o, "__dict__") else {s: getattr(o, s) for s in getattr(type(o), "__slots__", ())}
            keys = list(d.keys())
            items = [val(v, objs) for v in d.values()]
        elif isinstance(o, io.IOBase):
            kind = "file"
            items = ["closed" if o.closed else "open", getattr(o, "mode", "?"), repr(getattr(o, "name", "?"))]
            keys = ["state", "mode", "name"]
        elif type(o).__name__ in WEB_FIELDS and type(o).__module__.startswith(("requests", "urllib", "unittest.mock")):
            kind = type(o).__name__
            keys = WEB_FIELDS[kind]
            items = []
            for f in keys:
                try:
                    v = getattr(o, f, None)
                except Exception:  # e.g. Response.ok before a status is set
                    v = "?"
                if f == "headers":  # names only (values can hold tokens), minus requests' own defaults
                    import requests.utils
                    dflt = requests.utils.default_headers()
                    v = ", ".join(k for k in v if dflt.get(k) != v[k]) or "defaults only"
                elif isinstance(v, (set, frozenset)):
                    v = ", ".join(sorted(v))  # stable order
                elif isinstance(v, bytes):
                    v = v.decode("utf-8", "replace")
                r = v if isinstance(v, str) and (f in ("headers", "allowed_methods") or v == "?") else repr(v)
                items.append(r if len(r) <= 48 else r[:45] + "...")
        elif type(o).__name__ in ("map", "filter", "zip", "list_iterator", "tuple_iterator", "enumerate", "reversed"):
            kind = type(o).__name__
            items = ["lazy, not run yet"]
        else:
            kind = type(o).__name__
            r = repr(o)
            if isinstance(o, (types.MethodDescriptorType, types.BuiltinFunctionType)):
                kind, r = "built-in", o.__qualname__  # e.g. str.title
            elif isinstance(o, memoryview):
                kind, r = f"memoryview of {type(o.obj).__name__}", repr(o.tobytes())  # the bytes it can see, no address
            items = ["object"] if " at 0x" in r else [r if len(r) <= 28 else r[:25] + "..."]  # never show addresses
        e.update(kind=kind, items=items)
        if keys is not None:
            e["keys"] = keys
        return L

    def frames_of(frame):
        fs = []
        f = frame
        while f is not None and f.f_code.co_filename == "<lesson>":
            fs.append(f)
            f = f.f_back
        return list(reversed(fs))

    def snapshot(frame, extra=None):
        objs, frames = {}, []
        for f in frames_of(frame):
            if f.f_code.co_name == "<module>":
                name, loc = "global", g
            else:
                name, loc = f.f_code.co_name, f.f_locals
            vs = [[n, val(v, objs)] for n, v in list(loc.items()) if visible(n, v)]
            if extra and f is frame:
                vs.append([extra[0], val(extra[1], objs)])
            frames.append({"f": name, "v": vs})
        return frames, objs

    def record(frame, line, extra=None, call=None):
        frames, objs = snapshot(frame, None if extra == "raise" else extra)  # "raise" is a marker, not a (name, value) pair
        ojs = {k: json.dumps(v, sort_keys=True) for k, v in objs.items()}
        vjs = {f"{i}:{f['f']}:{n}": json.dumps(v) for i, f in enumerate(frames) for n, v in f["v"]}
        hot = [k for k, s in ojs.items() if prev[0].get(k) != s]
        hot += ["v:" + k for k, s in vjs.items() if prev[1].get(k) != s]
        prev[0], prev[1] = ojs, vjs
        text = buf.getvalue()
        out = text[outpos[0]:]
        outpos[0] = len(text)
        if call:
            note = f"Calls {call}(): a new frame opens for it."
        else:
            n = visits[line] = visits.get(line, 0) + 1
            note = notes.get(line, "")
            if isinstance(note, list):
                note = note[n - 1] if n - 1 < len(note) else ""
            elif n > 1:
                note = ""  # a plain note shows on the first pass through a loop only
            if extra == "raise":
                note, extra = note or "An exception is raised here and leaves this frame.", None
            if extra and not note:
                note = (f"Yields {describe(extra[1])} and pauses here." if extra[0] == "yielded" else f"Returns {describe(extra[1])}.")
        st = {"ln": line, "frames": frames, "objs": objs, "hot": hot, "note": note}
        if out:
            st["out"] = out.rstrip("\n")
        if call:
            st["call"] = call
        steps.append(st)
        if len(steps) > MAX_STEPS:
            raise RuntimeError("too many steps")

    def tracer(frame, event, arg):
        c = frame.f_code
        if c.co_filename != "<lesson>":
            return None
        if event == "call":
            if c.co_name != "<module>" and not (c.co_flags & inspect.CO_OPTIMIZED):
                return None  # class bodies: don't step through them
            if c.co_name in ("<lambda>", "<genexpr>", "<listcomp>", "<dictcomp>", "<setcomp>"):
                return None
            caller = frame.f_back
            if caller is not None and pend.get(caller):
                record(frame, pend[caller], call=c.co_name)
            return tracer
        if event == "line":
            raising.discard(frame)  # an exception was caught inside this frame
            if pend.get(frame):
                record(frame, pend[frame])
            pend[frame] = frame.f_lineno
        elif event == "exception":
            raising.add(frame)
        elif event == "return":
            if pend.get(frame):
                gen = c.co_flags & (inspect.CO_GENERATOR | inspect.CO_ASYNC_GENERATOR)
                is_yield = gen and frame.f_lasti >= 0 and arg is not None and _is_yield(frame)
                extra = None
                if frame in raising:
                    extra = "raise"
                elif c.co_name != "<module>":
                    extra = ("yielded", arg) if is_yield else ("return", arg)
                record(frame, pend[frame], extra=extra)
            pend[frame] = None
            raising.discard(frame)
        return tracer

    old, here = sys.stdout, os.getcwd()
    err = None
    tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    os.chdir(tmp.name)  # file lessons write real files, but only into a throwaway folder
    sys.stdout = buf
    sys.settrace(tracer)
    try:
        exec(compile(src, "<lesson>", "exec"), g)
    except Exception as ex:  # lesson pages may end in an error on purpose
        err = ex
    finally:
        sys.settrace(None)
        sys.stdout = old
        for o in keep:  # close any file a lesson left open so the folder can be removed
            if isinstance(o, io.IOBase):
                o.close()
        os.chdir(here)
        tmp.cleanup()
    if err is not None:
        line = f"{type(err).__name__}: {err}" if str(err) else type(err).__name__
        if steps:
            steps[-1]["out"] = (steps[-1].get("out", "") + "\n" + line).strip("\n")
            steps[-1]["err"] = True
    return steps


def describe(v):
    """Readable name for a value in a note: no memory addresses."""
    if isinstance(v, PRIM) and not isinstance(v, enum.Enum):
        r = repr(v)
        return r if len(r) <= 40 else r[:37] + "..."
    if isinstance(v, types.FunctionType):
        return f"the function {v.__name__}"
    return f"a {type(v).__name__} object"


def _is_yield(frame):
    import dis
    for ins in dis.get_instructions(frame.f_code):
        if ins.offset == frame.f_lasti:
            return ins.opname.startswith("YIELD")
    return False


def main(out_path):
    book, problems = [], []
    for ch in CHAPTERS:
        pages = []
        for p in ch["pages"]:
            src = textwrap.dedent(p["code"]).strip("\n")
            steps = trace_page(src, p.get("notes", {}))
            outs = "\n".join(s["out"] for s in steps if "out" in s).split("\n")
            outs = [o for o in outs if o != ""]
            mode = p.get("chk", "last")
            want = p["ch"][p["ans"]]
            got = {"last": outs[-1] if outs else "", "first": outs[0] if outs else "", "all": " / ".join(outs)}.get(mode)
            if mode != "none" and not (got == want or got.startswith(want)):
                problems.append(f"{ch['id']} / {p['t']}: answer {want!r} but Python printed {got!r}")
            pages.append({k: p[k] for k in ("t", "intro", "q", "ch", "ans", "why")} | {"code": src.split("\n"), "steps": steps})
            print(f"{ch['id']:<14} {len(steps):>3} steps  {p['t']}")
        book.append({k: ch[k] for k in ("id", "t", "blurb", "notes")} | {"new": ch.get("new", False), "pages": pages})
    if problems:
        print("\nANSWER MISMATCHES:\n" + "\n".join(problems))
        sys.exit(1)
    text = json.dumps(book, separators=(",", ":"))
    # Leak check: no real environment value may end up in the published file. Names only, never values.
    leaked = sorted(k for k, v in os.environ.items() if len(v) >= 8 and v in text)
    if leaked:
        print("\nENVIRONMENT VALUES FOUND IN OUTPUT (not written): " + ", ".join(leaked))
        sys.exit(1)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)  # site/<lang>/ is not in git
    Path(out_path).write_text(text, encoding="utf-8")
    print(f"\nwrote {out_path}: {len(book)} chapters, {sum(len(c['pages']) for c in book)} pages, "
          f"{Path(out_path).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1])
