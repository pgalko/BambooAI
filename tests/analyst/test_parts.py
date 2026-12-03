"""A long test script kept in parts (tests/parts.py, 0398): what a part needs is read from its code; the parts run in
order in one namespace, the ones asked for with the ones they need; an area that raises is reported once and passed
over; and the three suites kept so are whole - every part named once, every file a part.
Run: python3 tests/analyst/test_parts.py"""
import ast, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import parts  # noqa: E402

passed, failed = [], []
def check(name, cond, detail=""):
    (passed if cond else failed).append(name); print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


# ---- what a part reads and binds ----
_reads, _later, _binds, _imports = parts.names_of(
    "import json\nfrom os import path as p\n"
    "total = total + 1\n"                                  # read before it is bound
    "count += 1\n"                                         # an augmented assignment reads its target
    "for row in rows:\n    seen.append(row)\n"             # the loop's own name is bound before its body reads it
    "squares = [scale * n for n in numbers if n > floor]\n"      # a comprehension reads where it stands; its own name is no name of the script's
    "weighed = sum(weight * v for v in values)\n"
    "pairs = {k: [table[k][j] for j in cols] for k in keys}\n"
    "def f(a=default):\n    return a + offset + total\n"   # a default is read where the function is made; its body later
    "class C(Base):\n    kind = KIND\n"
    "with open(name) as fh:\n    fh.read()\n"
    "try:\n    pass\nexcept Wrong as err:\n    print(err)\n"
    "g = lambda v: v + shift\n")
check("names: a part reads what it uses before binding it - the right side of an assignment and of an augmented one, what a loop goes over, a default, a base class, what a comprehension "
      "uses, one inside another too - and not what it binds first: a loop's name, a `with`'s, an `except`'s; nor a comprehension's own names, which are no names of the script's",
      _reads == {"total", "count", "rows", "seen", "numbers", "scale", "floor", "sum", "weight", "values", "table", "cols", "keys", "default", "Base", "name", "Wrong", "open", "print"}, sorted(_reads))
check("names: what a function, a class body or a lambda reads is read later, when it runs - where the part binds the name nowhere; a name the part binds itself is its own",
      _later == {"offset", "KIND", "shift"}, sorted(_later))
check("names: what a part binds at the script's level, and which of it by an import",
      _binds == {"json", "p", "total", "count", "row", "squares", "weighed", "pairs", "f", "C", "fh", "err", "g"} and _imports == {"json", "p"}, (sorted(_binds), sorted(_imports)))

# ---- what a part needs ----
_dir = tempfile.mkdtemp()
def _part(name, text):
    with open(os.path.join(_dir, name + ".py"), "w", encoding="utf-8") as f:
        f.write(text)
_part("a", "x = 1\ndef f():\n    return x + y\n")
_part("b", "y = 2\nimport json\n")
_part("c", "x = x + 1\nout.append(f())\n")
_part("d", "for i in range(2):\n    out.append(i)\nz = [k for k in range(3)]\n")
_part("e", "w = z\nout.append(json.dumps(w))\n")
_part("g", "x = 50\n")
_part("h", "out.append(x)\n")
_names = ["a", "b", "c", "d", "e", "g", "h"]
_need = parts.needs(_dir, _names, {"json", "out"})
check("needs: a part needs the last part before it that binds a name it reads, and what that part needs - a name a function reads is looked for before the part that calls it, since it runs "
      "there; a part that only imports again what the script already has is not needed for it; a part that reads nothing of the others needs none",
      _need == {"a": [], "b": [], "c": ["a", "b"], "d": [], "e": ["d"], "g": [], "h": ["g"]}, _need)
check("needs: without a head that has the name, the part that imports it is needed", parts.needs(_dir, _names)["e"] == ["b", "d"], parts.needs(_dir, _names)["e"])
_UNSEEN = {"g": ("d",), "d": ("b",)}
_more = parts.needs(_dir, _names, {"json", "out"}, _UNSEEN)
check("needs: what a part needs in a way no name shows is said by the script, and is needed with what that needs in turn - by the part, and by a part that needs it",
      _more == {"a": [], "b": [], "c": ["a", "b"], "d": ["b"], "e": ["b", "d"], "g": ["b", "d"], "h": ["b", "d", "g"]}, _more)

# ---- the parts run ----
_space = {"out": [], "json": __import__("json")}
_ran = parts.run(_space, _dir, _names)
_only = {"out": [], "json": __import__("json")}
_ran_e = parts.run(_only, _dir, _names, ["e"])
_two = {"out": [], "json": __import__("json")}
_ran_ch = parts.run(_two, _dir, _names, ["h", "c"])
_picked = parts.pick(_dir, _names, ["g"], {"json", "out"}, _UNSEEN)
try:
    parts.run({"out": []}, _dir, _names, ["nope"])
    _no = None
except SystemExit as e:
    _no = str(e)
check("run: the parts run in the order they are named, in the one namespace given; asked for a part, only it and the parts it needs run - in the script's order, whatever the order asked "
      "in, and with what the script says it needs beside -, and a name that is no part's ends the script, saying which the parts are",
      _ran == _names and _space["out"] == [4, 0, 1, "[0, 1, 2]", 50] and _space["x"] == 50
      and _ran_e == ["d", "e"] and _only["out"] == [0, 1, "[0, 1, 2]"] and "x" not in _only
      and _ran_ch == ["a", "b", "c", "g", "h"] and _two["out"] == [4, 50] and _picked == ["b", "d", "g"]
      and "nope" in (_no or "") and "a, b, c, d, e, g, h" in (_no or ""), (_ran, _space["out"], _ran_e, _ran_ch, _picked, _no))

_part("p1", "out.append('one')\nraise ValueError('lost')\n")
_part("p2", "out.append('two')\n")
_part("p3", "out.append('three')\n")
_part("p4", "out.append('four')\n")
_part("p5", "raise KeyError('outside')\n")
_seen, _g = [], {"out": []}
_ran_g = parts.run(_g, _dir, ["p1", "p2", "p3", "p4"], guarded={"p1": "first area", "p2": "first area", "p3": "second area"}, crashed=lambda area, trace: _seen.append((area, trace)))
try:
    parts.run({"out": []}, _dir, ["p5", "p4"], guarded={"p4": "an area"}, crashed=lambda area, trace: _seen.append(area))
    _out = None
except KeyError as e:
    _out = e.args[0]
check("run: a part of an area that raises is reported once, under its area and with the trace; the rest of that area is passed over, and the script goes on with the area after it and "
      "with the parts of no area. A part of no area that raises ends the script, as it did before the script was kept in parts",
      _g["out"] == ["one", "three", "four"] and len(_seen) == 1 and _seen[0][0] == "first area" and "ValueError: lost" in _seen[0][1] and os.path.join(_dir, "p1.py") in _seen[0][1]
      and _ran_g == ["p1", "p2", "p3", "p4"] and _out == "outside", (_g["out"], _seen, _out))

# ---- the three suites kept in parts ----
SUITES = {"tests/analyst/test_analyst.py": {"PARTS": "tests/analyst/analyst_parts"},
          "tests/analyst/test_app_path.py": {"PARTS": "tests/analyst/app_path_parts"},
          "tests/e2e/test_stack.py": {"WALKS": "tests/e2e/stack_walks", "JOURNEY": "tests/e2e/stack_journey"}}
def _tuples(script):
    """What a script holds - its tuples of names, the areas it guards, what its parts lean on -, read from its source."""
    out = {}
    for node in ast.parse(open(os.path.join(ROOT, script), encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("PARTS", "WALKS", "JOURNEY", "FRAMING", "LEANS"):
            out[node.targets[0].id] = ast.literal_eval(node.value)
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "GUARDED":
            out["GUARDED"] = [k.value for k in node.value.keys]
    return out
_whole, _sizes = {}, {}
for _script, _folders in SUITES.items():
    _held = _tuples(_script)
    for _tuple, _folder in _folders.items():
        _named = list(_held.get(_tuple, ()))
        _files = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, _folder)) if f.endswith(".py"))
        _lines = {n: sum(1 for _ in open(os.path.join(ROOT, _folder, n + ".py"), encoding="utf-8")) for n in _files}
        for n in _files:
            compile(open(os.path.join(ROOT, _folder, n + ".py"), encoding="utf-8").read(), n, "exec")
        _whole[_folder] = bool(_named) and len(set(_named)) == len(_named) and sorted(_named) == _files and set(parts.needs(os.path.join(ROOT, _folder), _named)) == set(_named)
        _sizes[_folder] = max(_lines.values())
    _whole[_script] = set(_held.get("GUARDED", ())) <= set(_held.get("PARTS", ())) and sum(1 for _ in open(os.path.join(ROOT, _script), encoding="utf-8")) < 100
check("the three suites: each script names every file of its folder as a part, once, and nothing else; each part is Python that compiles, and what each needs can be read; the areas "
      "the host's script guards are parts of it; each script is under a hundred lines, and no part is over seven hundred",
      all(_whole.values()) and len(_whole) == 7 and max(_sizes.values()) < 700, (_whole, _sizes))

# ---- through a script: one part, the list, a name that is no part's ----
def _script(*args, script="tests/analyst/test_analyst.py"):
    r = subprocess.run([sys.executable, os.path.join(ROOT, script), *args], capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout, r.stderr
_one, _listed, _none = _script("turns_and_tree"), _script("--parts"), _script("turns_and_trees")
_first = list(_tuples("tests/analyst/test_analyst.py")["PARTS"])
check("through the engine's script: a part named on the command line runs alone where it needs none - its checks, and the summary counts them; --parts lists the parts in order, each with "
      "what it needs, and runs none; a name that is no part's ends the script with the parts' names and no check run",
      _one[0] == 0 and _one[1].count("\n  ok   ") + _one[1].startswith("  ok   ") == 19 and _one[1].rstrip().endswith("19 passed, 0 failed")
      and _listed[0] == 0 and [l.split("  <- ")[0] for l in _listed[1].splitlines()] == _first and "  ok   " not in _listed[1] and "\nthread  <- loop\n" in _listed[1]
      and _none[0] != 0 and "no part named turns_and_trees" in _none[2] and "  ok   " not in _none[1], (_one[0], _one[1][-200:], _listed[1][:200], _none))

# the walk in a browser: a scene goes on in the page where the scenes before it stopped
_walk, _lost = _script("--edition", "local", "--parts", script="tests/e2e/test_stack.py"), _script("--edition", "local", "no_such_scene", script="tests/e2e/test_stack.py")
_held = _tuples("tests/e2e/test_stack.py")
_scenes, _leans = list(_held["JOURNEY"])[:-1], _held["LEANS"]
_said = {l.split("  <- ")[0]: (l.split("  <- ") + [""])[1].split(", ") for l in _walk[1].splitlines()}
check("through the walk's script: --parts, beside the script's own options, lists the scenes without the closing one and starts no stack. A scene needs every scene before it - "
      "unless the script says what it leans on instead: then it needs that, with the opening its names show, and not the whole walk before it. A name that is no scene's ends "
      "the script before a stack is started - an option's value is not taken for a scene",
      "playwright not installed" in _walk[1] or (
          _walk[0] == 0 and list(_said) == _scenes and "edition:" not in _walk[1] and _leans and set(_leans) <= set(_scenes)
          and all(_said[s] == (_scenes[:k] or [""]) for k, s in enumerate(_scenes) if s not in _leans)
          and all("opening" in _said[s] and set(on) <= set(_said[s]) and len(_said[s]) < _scenes.index(s) for s, on in _leans.items())
          and _lost[0] != 0 and "no part named no_such_scene - " in _lost[2] and "edition:" not in _lost[1]), (_walk[0], _walk[1][:600], _walk[2][-300:], _lost))

print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
