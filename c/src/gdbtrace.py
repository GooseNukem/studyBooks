"""Runs inside gdb (gdb -batch -nx -x gdbtrace.py ./a.out). Steps through lesson.c one line at a time
and writes the steps as JSON, in the same shape the Python book uses.

Env: TB_SRC (lesson.c path), TB_NOTES (JSON notes by line), TB_OUT (program output file), TB_JSON (result).

Drawing rules:
- Scalars, and arrays/structs with no pointers to draw, sit inline in their frame: they live there.
- Heap blocks (from malloc) are objects with arrows, labelled live, freed or leaked.
- A pointer to a variable on the stack is written &name. Addresses are never shown.
"""
import json, os
import gdb

SRC = os.environ["TB_SRC"]
NOTES = {int(k): v for k, v in json.loads(os.environ.get("TB_NOTES", "{}")).items()}
OUTF = os.environ["TB_OUT"]
MAX_STEPS, MAX_ITEMS = 90, 10
LINES = open(SRC, encoding="utf-8").read().split("\n")

steps, prev, visits, labels, block_type = [], [{}, {}], {}, {}, {}
outpos = [0]
signal = [None]


def on_stop(ev):
    if isinstance(ev, gdb.SignalEvent) and ev.stop_signal not in ("SIGTRAP", "0"):
        signal[0] = ev.stop_signal


gdb.events.stop.connect(on_stop)


def ex(cmd):
    return gdb.execute(cmd, to_string=True)


def mine(fr):
    sal = fr.find_sal()
    return sal.symtab is not None and sal.symtab.filename.endswith("lesson.c")


def lesson_frames():
    """Frames from main (outermost) to the current one, lesson code only."""
    out, f = [], gdb.newest_frame()
    while f is not None:
        if mine(f):
            out.append(f)
        if f.name() == "main":
            break
        f = f.older()
    return list(reversed(out))


def heap():
    """[(addr, size, live)] from the tb_heap table that tb.h keeps."""
    n = int(gdb.parse_and_eval("tb_count"))
    t = gdb.parse_and_eval("tb_heap")
    return [(int(t[i]["p"]), int(t[i]["n"]), int(t[i]["live"])) for i in range(n)]


def block_at(addr, blocks):
    hit = None
    for i, (p, n, live) in enumerate(blocks):
        if p <= addr < p + max(n, 1):
            if live:
                return i, p, n, live
            hit = (i, p, n, live)  # freed: keep looking for a live block reusing the address
    return hit


def lab(key):
    if key not in labels:
        labels[key] = f"o{len(labels) + 1}"
    return labels[key]


def tname(t):
    s = str(t)
    return s.replace("struct ", "struct ") if s else "?"


class Snap:
    def __init__(self):
        self.objs, self.blocks, self.stack, self.refd = {}, heap(), [], set()

    def ptr(self, v, t):
        addr = int(v)
        if addr == 0:
            return "NULL"
        tgt = t.target().strip_typedefs()
        if tgt.code == gdb.TYPE_CODE_FUNC:
            b = gdb.block_for_pc(addr)
            return "&" + (b.function.name if b and b.function else "function")
        hit = block_at(addr, self.blocks)
        if hit:
            i, p, n, live = hit
            if live or (i, p) not in block_type:
                block_type[(i, p)] = tgt
            return {"r": self.block(i, p, n, live, addr)}
        if str(tgt) in ("FILE", "struct _IO_FILE"):
            return "FILE stream"
        for name, start, size, et, fn in self.stack:
            if start <= addr < start + size:
                nm = name if sum(1 for x in self.stack if x[0] == name) == 1 else f"{fn}:{name}"
                return f"&{nm}[{(addr - start) // et}]" if et else "&" + nm
        if tgt.sizeof == 1:  # char* to a string literal (read-only data)
            try:
                raw = bytes(gdb.selected_inferior().read_memory(addr, 40))
                return {"r": self.literal(addr, raw.split(b"\0")[0].decode("utf-8", "replace"))}
            except (gdb.error, gdb.MemoryError):
                pass
        return "?"

    def literal(self, addr, s):
        L = lab(("lit", addr))
        self.refd.add(L)
        if L not in self.objs:
            self.objs[L] = {"kind": "string literal (read-only)", "items": [json.dumps(s)]}
        return L

    def block(self, i, p, n, live, addr=None):
        L = lab(("heap", i, p))
        self.refd.add(L)
        if L in self.objs:
            return L
        e = self.objs[L] = {}
        if not live:
            e.update(kind="freed memory", items=["do not use"])
            return L
        et = block_type.get((i, p))
        if et is None or et.code == gdb.TYPE_CODE_VOID or et.sizeof == 0:
            et = gdb.lookup_type("unsigned char")
        cnt = max(1, n // et.sizeof)
        base = gdb.Value(p).cast(et.pointer())
        if et.sizeof == 1 and str(et) == "char":
            raw = bytes(int(base[k]) & 0xFF for k in range(min(n, 40)))
            s = raw.split(b"\0")[0].decode("utf-8", "replace")
            e.update(kind=f"heap char[{n}]", items=[json.dumps(s) + ("" if b"\0" in raw else " (no \\0!)")])
            return L
        if cnt == 1:
            e["kind"] = f"heap {tname(et)}"
            self.fill(e, base.dereference(), et)
            if "items" not in e:
                e["items"] = [self.val(base.dereference())]
        else:
            e["kind"] = f"heap {tname(et)}[{cnt}]"
            e["items"] = [self.val(base[k]) for k in range(min(cnt, MAX_ITEMS))] + (["..."] if cnt > MAX_ITEMS else [])
        return L

    def fill(self, e, v, t):
        t = t.strip_typedefs()
        if t.code in (gdb.TYPE_CODE_STRUCT, gdb.TYPE_CODE_UNION):
            fs = [f for f in t.fields() if f.name]
            e["keys"] = [f.name for f in fs]
            e["items"] = [self.val(v[f.name]) for f in fs]

    def val(self, v):
        t = v.type.strip_typedefs()
        c = t.code
        try:
            if c == gdb.TYPE_CODE_BOOL:
                return "true" if int(v) else "false"
            if c == gdb.TYPE_CODE_INT or c == gdb.TYPE_CODE_CHAR:
                n = int(v)
                if t.sizeof == 1 and "char" in str(t):
                    return repr(chr(n)) if 32 <= n < 127 else ("'\\0'" if n == 0 else str(n))
                return str(n)
            if c == gdb.TYPE_CODE_FLT:
                f = float(v)
                return f"{f:.7g}" if t.sizeof == 4 else repr(f)
            if c == gdb.TYPE_CODE_ENUM:
                return str(v)
            if c == gdb.TYPE_CODE_PTR:
                return self.ptr(v, t)
            if c == gdb.TYPE_CODE_ARRAY:
                lo, hi = t.range()
                et = t.target().strip_typedefs()
                if et.sizeof == 1 and "char" in str(et):
                    raw = bytes(int(v[k]) & 0xFF for k in range(lo, min(hi + 1, 40)))
                    s = raw.split(b"\0")[0].decode("utf-8", "replace")
                    return json.dumps(s) + ("" if b"\0" in raw else " (no \\0!)")
                items = [self.val(v[k]) for k in range(lo, min(hi + 1, lo + MAX_ITEMS))]
                if hi + 1 - lo > MAX_ITEMS:
                    items.append("...")
                return self.compound(items, None, f"{tname(et)}[{hi + 1 - lo}] (stack)")
            if c in (gdb.TYPE_CODE_STRUCT, gdb.TYPE_CODE_UNION):
                fs = [f for f in t.fields() if f.name]
                return self.compound([self.val(v[f.name]) for f in fs], [f.name for f in fs], f"{tname(t)} (stack)")
        except gdb.MemoryError:
            return "?"
        return "?"

    def compound(self, items, keys, kind):
        """Inline when nothing inside needs an arrow; otherwise an object box marked (stack)."""
        if not any(isinstance(x, dict) for x in items):
            body = ", ".join(f"{k}={x}" for k, x in zip(keys, items)) if keys else ", ".join(items)
            s = "{" + body + "}"
            return s if len(s) <= 40 else s[:37] + "...}"
        L = lab(("stack", kind, len(self.objs)))
        self.objs[L] = {"kind": kind, "items": items} | ({"keys": keys} if keys else {})
        self.refd.add(L)
        return {"r": L}


def frame_syms(fr, upto):
    """Arguments and locals in scope at this point, outer blocks first, declared on or before line upto."""
    try:
        b = fr.block()
    except RuntimeError:
        return []
    groups = []
    while b is not None and not (b.is_global or b.is_static):
        groups.append([s for s in b if (s.is_variable or s.is_argument) and (s.is_argument or s.line <= upto)])
        if b.function:
            break
        b = b.superblock
    seen, out = {}, []
    for g in reversed(groups):
        for s in g:
            if s.name in seen:
                out[seen[s.name]] = s  # inner block shadows outer
            else:
                seen[s.name] = len(out)
                out.append(s)
    return out


def globals_syms():
    sal = gdb.newest_frame().find_sal()
    if sal.symtab is None:
        return []
    out = []
    for b in (sal.symtab.global_block(), sal.symtab.static_block()):
        for s in b:
            if s.is_variable and s.symtab and s.symtab.filename.endswith("lesson.c") and not s.name.startswith("tb_"):
                out.append(s)
    return sorted(out, key=lambda s: s.line)


def snapshot(lines_by_frame):
    S = Snap()
    frames = lesson_frames()
    gl = globals_syms()
    plan = ([("global", None, gl)] if gl else []) + [
        (f.name(), f, frame_syms(f, lines_by_frame.get(i, 10 ** 6))) for i, f in enumerate(frames)]
    for name, f, syms in plan:  # stack address map first, so &name works across frames
        for s in syms:
            try:
                v = s.value(f) if f else s.value()
                a = v.address
                if a is not None:
                    t = v.type.strip_typedefs()
                    et = t.target().sizeof if t.code == gdb.TYPE_CODE_ARRAY else 0
                    S.stack.append((s.name, int(a), t.sizeof, et, name))
            except (gdb.error, RuntimeError):
                pass
    out = []
    for name, f, syms in plan:
        vs = []
        for s in syms:
            try:
                v = s.value(f) if f else s.value()
                vs.append([s.name, S.val(v)])
            except (gdb.error, RuntimeError):
                vs.append([s.name, "?"])
        out.append({"f": name, "v": vs})
    live = [(i, p, n) for i, (p, n, lv) in enumerate(S.blocks) if lv]
    for i, p, n in live:  # live blocks nothing points at: leaked
        L = lab(("heap", i, p))
        if L not in S.objs:
            S.block(i, p, n, 1)
            S.objs[L]["kind"] += " (leaked: nothing points here)"
    for L in [L for L, o in S.objs.items() if o.get("kind") == "freed memory" and L not in S.refd]:
        del S.objs[L]
    return out, S.objs


def read_out():
    try:
        with open(OUTF, "rb") as fh:
            fh.seek(outpos[0])
            b = fh.read()
    except OSError:
        return ""
    outpos[0] += len(b)
    return b.decode("utf-8", "replace")


def record(line, depth_lines, call=None, ret=None, err=None):
    frames, objs = snapshot(depth_lines)
    ojs = {k: json.dumps(v, sort_keys=True) for k, v in objs.items()}
    vjs = {f"{i}:{f['f']}:{n}": json.dumps(v) for i, f in enumerate(frames) for n, v in f["v"]}
    hot = [k for k, s in ojs.items() if prev[0].get(k) != s] + ["v:" + k for k, s in vjs.items() if prev[1].get(k) != s]
    prev[0], prev[1] = ojs, vjs
    out = read_out()
    if call:
        note = f"Calls {call}(): a new frame opens on the stack for it."
    else:
        n = visits[line] = visits.get(line, 0) + 1
        note = NOTES.get(line, "")
        if isinstance(note, list):
            note = note[n - 1] if n - 1 < len(note) else ""
        elif n > 1:
            note = ""
        if ret is not None and not note:
            note = f"Returns {ret}. Its frame is popped: its locals are gone." if ret else "Returns. Its frame is popped: its locals are gone."
    st = {"ln": line, "frames": frames, "objs": objs, "hot": hot, "note": note}
    if out:
        st["out"] = out.rstrip("\n")
        st["raw"] = out
    if call:
        st["call"] = call
    if err:
        st["out"] = (st.get("out", "") + "\n" + err).strip("\n")
        st["raw"] = st.get("raw", "") + "\n" + err + "\n"
        st["err"] = True
    steps.append(st)
    if len(steps) > MAX_STEPS:
        raise RuntimeError("too many steps")


def alive():
    try:
        gdb.newest_frame()
        return gdb.selected_inferior().pid > 0
    except gdb.error:
        return False


def settle(here):
    """After a step, move until we stop at the start of a line in lesson.c (skip tb.h helpers)."""
    fin = False
    for _ in range(50):
        if not alive() or signal[0]:
            return
        f = gdb.newest_frame()
        if not mine(f):
            ex("finish")
            fin = True  # back from a helper: maybe mid-statement
            continue
        sal = f.find_sal()
        if f.pc() != sal.pc or (fin and sal.line == here):  # gcc can split one line into several entries
            fin = False
            ex("step")
            continue
        return


def closing_line(f):
    """The line of the function's closing brace: where gcc puts its epilogue."""
    b = f.block()
    while b.function is None:
        b = b.superblock
    return gdb.find_pc_line(b.end - 1).line


def done(pend):
    """Per frame, the last line that has finished: a caller is still in the middle of its call line."""
    return {i: l - 1 for i, l in enumerate(pend)}


def main():
    ex("set pagination off")
    ex("set confirm off")
    ex("set startup-with-shell on")
    ex("break main")
    ex(f"run > {OUTF} 2>&1")
    pend = [lesson_frames()[-1].find_sal().line]  # pending line per depth, main first
    while True:
        depth = len(pend)
        f = gdb.newest_frame()
        fname = f.name()
        here = pend[-1]
        closing = here == closing_line(f)
        if closing and fname == "main":
            break
        ret = None
        if closing:
            r = ex("finish")
            ret = r.split("Value returned is", 1)[1].split("=", 1)[1].strip() if "Value returned is" in r else ""
            if ret.count("0x") == 1 and '"' in ret:  # a char *: show the text, not the address
                ret = "a pointer to " + ret[ret.index('"'):]
            elif "0x" in ret:  # never show addresses
                ret = "NULL" if ret.endswith(" 0x0") else ("a pointer" if ret.count("0x") == 1 else "a value holding pointers")
        else:
            ex("step")
            settle(here)
        if signal[0]:
            names = {"SIGSEGV": "Segmentation fault (the program crashed)", "SIGABRT": "Aborted (the C library stopped the program)",
                     "SIGFPE": "Floating point exception (the program crashed)"}
            record(here, done(pend) | {depth - 1: here}, err=names.get(signal[0], signal[0]))
            return
        if not alive():
            record(here, {}, err=None)
            return
        now = lesson_frames()
        line = now[-1].find_sal().line
        if ret is not None:
            pend.pop()
            record(here, done(pend), ret=ret)
            f = gdb.newest_frame()
            sal = f.find_sal()
            if f.pc() == sal.pc and sal.line != pend[-1]:  # nothing left on the call line (a void call)
                record(pend[-1], done(pend) | {len(pend) - 1: pend[-1]})
                pend[-1] = sal.line
            continue
        if len(now) > depth:  # stepped into a call
            record(pend[-1], done(pend) | {depth: 0}, call=now[-1].name())
            pend.append(line)
        elif len(now) < depth:  # returned without a closing brace stop (e.g. a crash path)
            pend.pop()
            record(here, done(pend))
            pend[-1] = line
        else:
            record(here, done(pend) | {depth - 1: here})
            pend[-1] = line


try:
    main()
    res = {"steps": steps}
except Exception as e:  # report, never hang
    res = {"steps": steps, "error": f"{type(e).__name__}: {e}"}
with open(os.environ["TB_JSON"], "w", encoding="utf-8") as fh:
    json.dump(res, fh)
gdb.execute("kill", to_string=True) if alive() else None
