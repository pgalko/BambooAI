"""A long test script kept in parts.

Three of the suites are one script each by nature - the engine's, the host's and the walk in a browser: each runs
from its first line to its last, and its sections build on what the sections before them set up. Each stays one
script. Its sections stand in files of their own, one to an area, and the script - which keeps its name, its head
and its summary - runs them in the order it names them, in its own namespace, as if they stood in it one after
another:

    python3 tests/analyst/test_analyst.py                 the whole suite, as ever
    python3 tests/analyst/test_analyst.py draft           one part, with the parts before it that it needs
    python3 tests/analyst/test_analyst.py --parts         the parts in order, each with the parts it needs

What a part needs is read from the code and kept in no list: the parts before it that bind a name it reads
(needs()). What the names do not say is not found - a part that leans on a file an earlier part wrote, or on how
many calls were made so far: run alone, such a part fails where the whole suite passes. Where a script knows of
it, it says so (`unseen`): the scenes of a walk in a browser go on in the page where the scenes before them
stopped. The whole suite is the measure; a part run alone is the quick look while the code under it is being
changed.

The sections of such a script share what they set up, so a part seldom stands alone: the time a part saves is the
time of the parts it does not need.
"""
import ast
import os
import symtable
import sys
import traceback


def _file(folder, name):
    return os.path.join(folder, name + ".py")


def _source(folder, name):
    with open(_file(folder, name), encoding="utf-8") as f:
        return f.read()


def names_of(source, path="<part>"):
    """(reads, later, binds, imports) of a part. `reads`: the names it reads at the script's level before it binds
    them itself - a comprehension there reads where it stands. `later`: the names read inside a function, a class
    or a lambda that the part binds nowhere - read when that runs, which may be in a part after this one.
    `binds`: the names it binds at the script's level; `imports`: those of them an import binds."""
    reads, binds, imports, own = set(), set(), set(), []      # own: the names of the comprehensions being walked

    def walk(node):
        """A statement in the order it runs: what an assignment reads comes before what it binds."""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            head = node.bases + [k.value for k in node.keywords] if isinstance(node, ast.ClassDef) else node.args.defaults + [d for d in node.args.kw_defaults if d]
            for part in node.decorator_list + head:
                walk(part)
            binds.add(node.name)
        elif isinstance(node, ast.Lambda):
            for part in node.args.defaults + [d for d in node.args.kw_defaults if d]:
                walk(part)
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            walk(node.generators[0].iter)             # the first of them is taken before the comprehension has names
            own.append({n.id for g in node.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)})
            for part in [g.iter for g in node.generators[1:]] + [p for g in node.generators for p in g.ifs] + [getattr(node, f) for f in ("elt", "key", "value") if hasattr(node, f)]:
                walk(part)
            own.pop()
        elif isinstance(node, ast.Name):
            if any(node.id in names for names in own):
                pass                                   # the comprehension's own, and no name of the script's
            elif not isinstance(node.ctx, ast.Load):
                binds.add(node.id)
            elif node.id not in binds:
                reads.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.update((a.asname or a.name).split(".")[0] for a in node.names)
            binds.update(imports)
        elif isinstance(node, ast.AugAssign):
            walk(node.value)
            walk(ast.copy_location(ast.Name(id=node.target.id, ctx=ast.Load()), node.target) if isinstance(node.target, ast.Name) else node.target)
            walk(node.target)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            for part in [node.value] + (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if part is not None:
                    walk(part)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            for part in [node.iter, node.target] + node.body + node.orelse:
                walk(part)
        elif isinstance(node, ast.ExceptHandler):
            if node.type is not None:
                walk(node.type)
            if node.name:
                binds.add(node.name)
            for part in node.body:
                walk(part)
        else:
            for part in ast.iter_child_nodes(node):
                walk(part)

    walk(ast.parse(source, path))
    inside = set()

    def scopes(table, level):
        """`level`: whether `table` is the script's level - or a comprehension there, which the walk above has read.
        Whether a comprehension has a table of its own depends on the kind and on the Python."""
        for child in table.get_children():
            there = level and child.get_name() in ("listcomp", "setcomp", "dictcomp", "genexpr")
            if not there:
                inside.update(s.get_name() for s in child.get_symbols() if s.is_global() and s.is_referenced())
            scopes(child, there)

    scopes(symtable.symtable(source, path, "exec"), True)
    return reads, inside - binds, binds, imports


def needs(folder, names, given=(), unseen=None):
    """A part -> the parts before it that it needs, in the order they run: for each name it reads, the last part
    before it that binds the name - and what those parts need in turn. A name read inside a function is looked for
    among the parts before the one that needs the function: the function runs there. `given`: the names the script
    has before its parts run; a part that imports one of them again is not needed for it. `unseen`: a part -> the
    parts it needs in a way no name shows, as the script says it."""
    last, first, later, out = {}, {}, {}, {}
    for name in names:
        reads, later[name], binds, imports = names_of(_source(folder, name), _file(folder, name))
        first[name] = {last[r] for r in reads if r in last} | set((unseen or {}).get(name, ()))      # as things stand where the part runs
        need, todo = set(), [name]
        while todo:
            part = todo.pop()
            for other in first[part] | {last[r] for r in later[part] if r in last}:
                if other not in need:
                    need.add(other)
                    todo.append(other)
        out[name] = [n for n in names if n in need]
        last.update((b, name) for b in binds if not (b in imports and b in given))
    return out


def pick(folder, names, asked=(), given=(), unseen=None):
    """The parts to run, in the order they run: all of them, or - where `asked` names parts - those with the parts
    they need (`given`, `unseen`: as needs() takes them). '--parts' among `asked` prints the parts, each with the
    parts it needs, and the script ends there; a name that is no part's ends it too, saying which the parts are."""
    asked = list(asked)
    if "--parts" in asked:
        for name, need in needs(folder, names, given, unseen).items():
            print(f"{name}" + (f"  <- {', '.join(need)}" if need else ""))
        sys.exit(0)
    unknown = [a for a in asked if a not in names]
    if unknown:
        sys.exit(f"no part named {', '.join(unknown)} - the parts: {', '.join(names)}")
    if not asked:
        return list(names)
    need = needs(folder, names, given, unseen)
    chosen = {n for a in asked for n in [a] + need[a]}
    return [n for n in names if n in chosen]


def run(space, folder, names, asked=(), guarded=None, crashed=None):
    """The parts run in order in `space`, the script's own namespace - those pick() gives for `asked`. `guarded`:
    a part -> its area, by the words a failure of the area is reported under. A part of an area that raises is
    reported - `crashed(area, the trace)` -, the rest of that area is passed over and the script goes on with what
    follows it, as when the area stood in one `try`. A part of no area that raises ends the script, as it did.
    Returns the parts that were run, in order."""
    todo = pick(folder, names, asked, set(space))
    guarded, lost = guarded or {}, None
    for name in todo:
        area = guarded.get(name)
        if area is not None and area == lost:
            continue                                   # a part before it in its area raised
        code = compile(_source(folder, name), _file(folder, name), "exec")
        if area is None:
            exec(code, space)
            continue
        try:
            exec(code, space)
        except Exception:                              # noqa: BLE001
            lost = area
            crashed(area, traceback.format_exc())
    return todo
