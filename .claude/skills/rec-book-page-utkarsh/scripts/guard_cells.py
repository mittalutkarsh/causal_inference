"""Make framework-dependent notebook cells skip cleanly when the library is missing.
Cells tagged `tag` are wrapped in `if FLAG:`; the first one also defines FLAG via importlib.util.find_spec."""
import textwrap


def guard(cells, tag, flag, modules, what):
    first = True
    for c in cells:
        if c["cell_type"] != "code" or tag not in (c.get("metadata", {}).get("tags") or []):
            continue
        src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
        body = "if " + flag + ":\n" + textwrap.indent(src, "    ") + f"\nelse:\n    print('Skipped: needs {what}.')"
        if first:
            check = " and ".join(f"importlib.util.find_spec({m!r}) is not None" for m in modules)
            body = f"import importlib.util\n{flag} = {check}\nprint('{what} available:', {flag})\n" + body
            first = False
        c["source"] = body
    return cells
