"""The tag-word method: one way of thinking for every problem this week.

  1. Tag every object with a letter that says where it goes.
  2. Count the words the tags can spell: n! ÷ (each letter's repeats)!.
     Separate words multiply; separate cases add.
  3. Look-alike groups (same size, no names)? Write the group word and divide by its repeats!.
  4. Check a tiny case you can list.

Every count drawn here is computed by enumeration AND by the formula (stories.V asserts they agree).
"""
from itertools import combinations
from math import factorial as F
import visuals as v
from stories import V, fmt

PLAN = ["Tag every object", "Count with order, then remove it", "Look-alike groups?", "Check a tiny case"]
PLAN_LONG = [
    "Tag every object with a letter that says where it goes.",
    "Count with order (the rule of product treats every tag as different and in a line), then remove the order: divide by each repeated tag's repeats!. Two separate words multiply; separate cases add.",
    "Look-alike groups (same size, no names)? Remove their order too: write the group word and divide by its repeats!.",
    "Check a tiny case you can list.",
]

TAG_PAINT = {}
_PALETTE = ["p1", "p2", "p3", "p4", "p5", "p6"]


def paint_for(letter):
    if letter in ("L", "·"):
        return "pl"
    if letter not in TAG_PAINT:
        TAG_PAINT[letter] = _PALETTE[len(TAG_PAINT) % len(_PALETTE)]
    return TAG_PAINT[letter]


def letter_counts(tags):
    """Counts per letter, in reading order, with digits ascending and the 'leave' tag L last."""
    out = {}
    for t in tags:
        out[t] = out.get(t, 0) + 1
    keys = sorted(out, key=lambda k: (k == "L", 0 if not k.isdigit() else 1, int(k) if k.isdigit() else 0))
    first = {}
    for i, t in enumerate(tags):
        first.setdefault(t, i)
    keys = sorted(out, key=lambda k: (k == "L", k.isdigit(), int(k) if k.isdigit() else first[k]))
    return {k: out[k] for k in keys}


def words_formula(counts):
    n = sum(counts)
    r = F(n)
    for c in counts:
        r //= F(c)
    return r


def words_brute(counts):
    """Enumerate every word: choose positions for letter 1, then letter 2 among what's left, ... (counts leaves)."""
    counts = [c for c in counts if c > 0]
    n = sum(counts)

    def rec(free, i):
        if i == len(counts) - 1:
            return 1
        total = 0
        for chosen in combinations(free, counts[i]):
            s = set(chosen)
            total += rec([x for x in free if x not in s], i + 1)
        return total

    return rec(list(range(n)), 0)


def count_words(name, tags=None, counts=None):
    if counts is None:
        counts = list(letter_counts(tags).values())
    return V(f"{name}: words", words_brute(counts), words_formula(counts))


def word_formula_text(counts_by_letter):
    n = sum(counts_by_letter.values())
    den = [f"{c}!" for c in counts_by_letter.values() if c > 1]
    if not den:
        return f"{n}!"
    return f"{n}! ÷ (" + " × ".join(den) + ")" if len(den) > 1 else f"{n}! ÷ {den[0]}"


# ------------------------------------------------------------------ pictures
def tag_row(objs, tags, label="tagged objects", note=None, per_row=None, ow=None):
    """Each object as a chip with its tag letter in a tile underneath."""
    n = len(objs)
    ow = ow or max(34, 9 * max(len(str(o)) for o in objs) + 14)
    per_row = per_row or min(n, max(1, 560 // (ow + 8)))
    rows = (n + per_row - 1) // per_row
    W = per_row * (ow + 8) + 12
    rh = 74
    H = rows * rh + 8 + (22 if note else 0)
    b = ""
    for i, (o, t) in enumerate(zip(objs, tags)):
        r, c = divmod(i, per_row)
        x, y = 8 + c * (ow + 8), 6 + r * rh
        b += v.chip(x, y, str(o), "", w=ow, h=26)
        b += f'<line x1="{x + ow / 2}" y1="{y + 27}" x2="{x + ow / 2}" y2="{y + 36}" class="edge"/>'
        tw = 30
        b += f'<rect x="{x + (ow - tw) / 2}" y="{y + 37}" width="{tw}" height="28" rx="5" class="tile {paint_for(t)}"/>'
        b += v.text(x + ow / 2, y + 57, t, "tilet")
    if note:
        b += v.text(W / 2, H - 6, note, "cap")
    return v.svg(W, H, b, label)


def word_pic(tags, label="tag word", note=None):
    """The tag word, plus how many of each letter."""
    cnt = letter_counts(tags)
    tw = 26 if len(tags) <= 14 else 20
    W = max(len(tags) * (tw + 3) + 20, 200)
    H = 76 + (22 if note else 0)
    b = ""
    for i, t in enumerate(tags):
        x = 10 + i * (tw + 3)
        b += f'<rect x="{x}" y="6" width="{tw}" height="{tw + 2}" rx="4" class="tile {paint_for(t)}"/>'
        b += v.text(x + tw / 2, 6 + tw / 2 + 6, t, "tilet sm")
    summary = ",  ".join(f"{c} × {l}" for l, c in cnt.items())
    b += v.text(W / 2, 58, summary, "cap")
    if note:
        b += v.text(W / 2, H - 6, note, "cap")
    return v.svg(W, H, b, label)


def group_word_pic(groups, label="group word", note=None):
    """groups: list of (letter, group label, size word)."""
    def sub(size):
        return f"size {size}" if str(size).isdigit() else size
    return v.letter_groups([(l, g, "p1" if l == "A" else ("p3" if l == "B" else "p5"), sub(sz)) for l, g, sz in groups],
                           label=label, note=note)


# ------------------------------------------------------------------ count with order, then remove the order
def ordered_text(n, L):
    """The rule-of-product count: n × (n−1) × … over the tags that get placed in order (L's never do)."""
    k = n - L
    fac = [n - i for i in range(k)]
    if k <= 6:
        return " × ".join(str(x) for x in fac)
    return f"{n}!" if L == 0 else f"{n}! ÷ {L}!"


def order_frames(key, p):
    from math import perm
    from itertools import permutations as _pm
    n = sum(p.counts.values())
    L = p.counts.get("L", 0)
    ordered = F(n) // F(L)
    if n <= 10:
        V(f"{key} {p.name}: count with order", len(list(_pm(range(n), n - L))), ordered)
    else:
        V(f"{key} {p.name}: count with order", perm(n, n - L), ordered)
    p.ordered = ordered
    reps = [(l, c) for l, c in p.counts.items() if l != "L" and c > 1]
    word = p.tags if len(p.tags) == n else "".join(l * c for l, c in p.counts.items())
    otext = ordered_text(n, L)
    lead = ("Count with order: the rule of product treats every tag as different and in a line. "
            if L == 0 else "Count with order: pick the tagged ones one at a time. ")
    pic1 = v.vstack(word_pic(word), v.calc([otext, "=", fmt(ordered)], "count with order")) if n <= 24 else \
        v.calc([otext, "=", fmt(ordered)], "count with order")
    out = [Fr(2, pic1, lead + f"{otext} = {fmt(ordered)}.")]
    if not reps:
        assert ordered == p.value
        out[0]["text"] += " Every tag is different, so there's no order to remove."
        return out
    div = 1
    for _, c in reps:
        div *= F(c)
    assert ordered // div == p.value, (key, ordered, div, p.value)
    # the bundle: orders of one repeated tag's objects, like the teacher's ADG = AGD = DAG = ...
    l0, c0 = reps[0]
    objs = [o for o, t in zip(p.objs, p.tags) if t == l0] if len(p.tags) == len(p.objs) else []
    if len(reps) == 1 and c0 <= 3 and len(objs) == c0:
        short = [o[0] for o in objs] if len({o[0] for o in objs}) == len(objs) and max(len(o) for o in objs) > 2 else list(objs)
        orders = list(_pm(short))
        pic2 = v.bundle(orders, short, label="orders of one group", cols=1 if c0 <= 2 else 2)
        what = f"{' '.join(objs)} {'=' if c0 > 1 else ''} " + " = ".join("".join(o) for o in orders[1:3]) + " = …"
        rtext = (f"Remove the order: {', '.join(objs)} were counted once for every order, {c0}! = {F(c0)} times "
                 f"({''.join(orders[0])} = {''.join(orders[1])} = …), but they are one group.")
    else:
        by_size = {}
        for l, c in reps:
            by_size.setdefault(c, []).append(l)
        lines = [f"{'each of ' if len(ls) > 1 else ''}{', '.join(ls)}: counted {c}! = {fmt(F(c))} times" for c, ls in by_size.items()]
        pic2 = v.card(lines, "remove the order", W=360)
        rtext = ("Remove the order inside each group: every group was counted once for each order of its members"
                 + (", and the copies multiply." if len(reps) > 1 else "."))
    terms = " × ".join(f"{c}!" for _, c in reps)
    if p.split:
        rtext = rtext.replace("Remove the order inside each group:", "Remove the order inside each group (the teacher's 'groups whose order is being removed'):")
    out.append(Fr(2, pic2, rtext))
    shown = terms if len(reps) == 1 else (f"({terms})" if len(reps) <= 2 else fmt(div))
    out.append(Fr(2, v.calc([fmt(ordered), "÷", shown, "=", fmt(p.value)], "remove the order"),
                  f"{fmt(ordered)} ÷ {fmt(div)} = {fmt(p.value)}. The same as the tag-word formula {p.formula}."))
    if p.split:
        out += bag_by_bag_frames(key, p)
    return out


def bag_by_bag_frames(key, p):
    """The class way (Example 1.4): choose each group from what's left, then watch the factorials cancel."""
    from itertools import combinations as _cb
    from math import comb
    order = [(l, c) for l, c in p.counts.items() if l != "L"] + ([("L", p.counts["L"])] if "L" in p.counts else [])
    left = sum(p.counts.values())
    rows, fracs, vals = [], [], []
    for i, (l, c) in enumerate(order):
        val = comb(left, c)
        V(f"{key} {p.name}: choose {l} {c} of {left}", len(list(_cb(range(left), c))), val)
        name = "the rest (L)" if l == "L" else f"{p.unit} {l}"
        rows.append([name, f"{c} from the {left} left", f"{left}C{c} = {fmt(val)}"])
        fracs.append((f"{left}!", [f"{c}!", f"{left - c}!"]))
        vals.append(val)
        left -= c
    prod = 1
    for x in vals:
        prod *= x
    assert prod == p.value, (key, prod, p.value)
    n = sum(p.counts.values())
    cancel = [f[1][1] for f in fracs[:-1]]       # the (left − c)! that reappears as the next numerator
    final = f"{n}! ÷ (" + " · ".join(f"{c}!" for _, c in order) + ")"
    out = [Fr(2, v.table([p.unit, "choose", "ways"], rows),
              f"Same count, the class way (Example 1.4): fill one {p.unit} at a time, choosing from whoever is left. "
              + ("The last one takes the rest: k! ÷ (k! × 0!) = 1, because 0! = 1. " if True else "")
              + " × ".join(fmt(x) for x in vals) + f" = {fmt(prod)}."),
           Fr(2, v.cancel_chain(fracs, (f"{n}!", [f"{c}!" for _, c in order])),
              "Write each choose as factorials: each bottom 'left over' factorial is the next top, so the "
              + " and ".join(cancel) + " cancel (struck in red). What's left is " + final
              + ": the groups whose order is being removed. Exactly step 2's division.")]
    return out


# ------------------------------------------------------------------ frame helpers
def Fr(step, pic, text, ask=None):
    return {"step": step, "pic": pic, "text": text, "ask": ask}


class Part:
    """One tag word. objs/tags: the full objects and their tags, or a shown sample with `counts` given."""

    def __init__(self, name, objs, tags, legend, counts=None, formula=None, value=None, sample_note=None, pic=None,
                 count_text=None, tag_text=None, ask=None, ow=None, split=False, unit="group"):
        self.name, self.objs, self.tags, self.legend = name, objs, tags, legend
        self.counts = counts or letter_counts(tags)
        self.formula = formula or word_formula_text(self.counts)
        self.value = value if value is not None else count_words(name, counts=list(self.counts.values()))
        self.sample_note = sample_note
        self.pic = pic
        self.count_text = count_text
        self.tag_text = tag_text
        self.ask = ask
        self.ow = ow
        self.custom = value is not None
        self.split, self.unit = split, unit


def build_story(key, parts, combine=None, look=None, tiny=None, tempting=None, answer=None, extra2=None,
                part_word_pics=True):
    """parts: list of Part. combine: '×', '+', '−' or None. look: dict(yes, groups, divisor_terms, reason, pic).
    tiny: dict(items, text, cols, cellw, note). tempting: list of (calc parts, text) shown crossed in step 2."""
    frames = []
    for p in parts:
        tpic = p.pic or tag_row(p.objs, p.tags, note=p.sample_note, ow=p.ow)
        frames.append(Fr(1, tpic, p.tag_text or f"Tag each one: {p.legend}.", p.ask))
    ordered_vals = set()
    for p in parts:
        if p.custom:
            frames.append(Fr(2, v.calc([p.formula, "=", fmt(p.value)], "count"), p.count_text))
            continue
        frames += order_frames(key, p)
        ordered_vals.add(p.ordered)
    total = parts[0].value
    if combine and len(parts) > 1:
        calc = []
        for i, p in enumerate(parts):
            if i:
                calc.append(combine)
            calc.append(fmt(p.value))
        for p in parts[1:]:
            total = total * p.value if combine == "×" else total + p.value if combine == "+" else total - p.value
        calc += ["=", fmt(total)]
        why = {"×": "Every word of the first kind goes with every word of the second kind, so multiply.",
               "+": "The cases can't overlap, so add.",
               "−": "Take away the ones that don't count."}[combine]
        frames.append(Fr(2, v.calc(calc, "combine"), why))
    for parts_c, text in (tempting or []):
        last = parts_c[-1].replace(",", "")
        if last.isdigit() and int(last) in ordered_vals:
            continue            # that "tempting" count is now step 2's own "count with order"
        frames.append(Fr(2, v.calc(parts_c, "tempting", crossed=True), text))
    frames += extra2 or []
    if look and look.get("yes"):
        div = 1
        for c in look["divisor_terms"]:
            div *= F(c)
        terms = " × ".join(f"{c}!" for c in look["divisor_terms"])
        # Example 1.5 on the board: "Answer: 252?" crossed out, then "these arrangements are the same",
        # then "remove order/distinction from the two bags".
        sp = next((q for q in parts if getattr(q, "split", False)), None)
        if sp is not None:
            unit = sp.unit if sp.unit != "group" else "group"
            ng = len(look["groups"])
            names = {2: f"a first {unit} and a second {unit}", 3: f"a first, a second and a third {unit}"}.get(
                ng, f"the {unit}s first, second, third and so on")
            frames.append(Fr(3, v.calc([fmt(total) + "?"], "answer?", crossed=True, note="not finished yet"),
                             f"Answer: {fmt(total)}? Not yet. Counting {unit} by {unit} quietly named {names}, "
                             f"but the {unit}s here look alike."))
            by = {}
            for o, t in zip(sp.objs, sp.tags):
                by.setdefault(t, []).append(str(o))
            letters = [l for l in by if l != "L"]
            pair = next(((x, y) for i, x in enumerate(letters) for y in letters[i + 1:] if len(by[x]) == len(by[y])), None)
            if pair:
                g1, g2 = by[pair[0]], by[pair[1]]
                frames.append(Fr(3, v.same_split([g1, g2], [g2, g1], note="these arrangements are the same"),
                                 f"{''.join(g1)} in one {unit} and {''.join(g2)} in the other, or the other way round: the teacher's "
                                 f"words, 'these arrangements are the same'. Every split was counted once for each order of the look-alike {unit}s."))
        frames.append(Fr(3, look.get("pic") or group_word_pic(look["groups"], note="the groups spell " + " ".join(g[0] for g in look["groups"])),
                         look["text"], look.get("ask")))
        final = total // div
        assert total % div == 0
        unit_word = (sp.unit if sp is not None else "group")
        frames.append(Fr(3, v.calc([fmt(total), "÷", f"({terms})" if len(look["divisor_terms"]) > 1 else terms, "=", fmt(final)], "divide",
                                   note=f"remove order / distinction from the {unit_word}s"),
                         f"Final answer: {fmt(total)} ÷ {fmt(div)} = {fmt(final)}. In the teacher's words: remove the order (the "
                         f"distinction) from the {unit_word}s."))
        total = final
        frames += look.get("more", [])
    else:
        reason = (look or {}).get("reason", "nothing here can trade places without changing the answer")
        frames.append(Fr(3, (look or {}).get("pic") or v.card(["No look-alike groups"], "no look-alikes", W=260, note=None),
                         f"Look-alike groups? No: {reason}. Nothing to divide."))
        frames += (look or {}).get("more", [])
    if answer is not None:
        assert total == answer, (key, total, answer)
    if tiny:
        V(f"{key}: tiny list", len(tiny["items"]), tiny["value"])
        frames.append(Fr(4, v.outcome_list(tiny["items"], cols=tiny.get("cols", 4), cellw=tiny.get("cellw"), note=tiny.get("note")),
                         tiny["text"]))
    return frames, total
