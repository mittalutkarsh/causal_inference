"""Week 5 notes: multiplication = "and" (break into steps), addition = "or" (separate into cases)."""
from itertools import product
from math import comb
import visuals as v
from stories import Cf, V

shirts, pants = ["red", "blue", "green"], ["jeans", "shorts"]
outfits = [f"{s} + {p}" for s, p in product(shirts, pants)]
V("w5 outfits", len(outfits), 3 * 2)
cakes, creams = ["chocolate cake", "carrot cake", "lemon cake"], ["vanilla cone", "mint cone"]
desserts = cakes + creams
V("w5 desserts", len(set(desserts)), 3 + 2)
fruits, red_things = {"apple", "banana", "grape"}, {"apple", "tomato"}
V("w5 overlap union", len(fruits | red_things), 3 + 2 - 1)
V("w5 jerseys", comb(2, 2) * 5 + 2 * comb(5, 2), 25)
V("w5 and-then-or", 3 * 2 + 4, 10)

AND_STORY = [
    Cf(v.card(["Multiplication = “and”", "break something into steps", "“first ___, and then ___”"], "the teacher's rule", W=380),
       "The teacher's first rule. If you can say “first ___, and then ___”, you are breaking the job into steps, and steps multiply."),
    Cf(v.chips_row(shirts + pants, {s: "picked" for s in ["blue", "jeans"]}, w=64, caption="first a shirt, and then pants"),
       "Choose an outfit: first a shirt (red, blue or green), and then pants (jeans or shorts). One outfit: blue + jeans."),
    Cf(v.tree([(s, [(f"{s[0].upper()}+{p[0].upper()}", None) for p in pants]) for s in shirts], counts=["shirt", "pants"], leaf_w=50),
       "The tree: 3 branches for the shirt, and from every shirt the same 2 branches for pants. 3 groups of 2."),
    Cf(v.slots([{"lab": "first: shirt", "n": "3"}, {"lab": "and then: pants", "n": "2"}], result="6"), "So multiply: 3 × 2 = 6 outfits."),
    Cf(v.outcome_list(outfits, cols=2, cellw=130), "Check by listing all of them: 6."),
    Cf(v.card(["multiply only if every first choice", "has the same number of second choices"], "careful", W=400),
       "Careful: multiplying works because every shirt has the same 2 pants. If the number of choices changes, split into cases instead.",
       ask="What if the green shirt only goes with jeans?"),
]
OR_STORY = [
    Cf(v.card(["Addition = “or”", "separate something into cases", "“either ___ or ___”"], "the teacher's rule", W=380),
       "The teacher's second rule. If you can say “either ___ or ___”, you are separating the job into cases, and cases add."),
    Cf(v.vstack(v.outcome_list(cakes, cols=3, cellw=120, note="either a cake (3)"), v.outcome_list(creams, cols=2, cellw=120, note="or an ice cream (2)")),
       "Pick one dessert: either a cake (3 kinds) or an ice cream (2 kinds). You get one dessert, not one of each."),
    Cf(v.calc(["3", "+", "2", "=", "5"], "add"), "So add: 3 + 2 = 5 desserts."),
    Cf(v.vstack(v.outcome_list(sorted(fruits), cols=3, cellw=90, hl={"apple"}, note="fruits"),
                v.outcome_list(sorted(red_things), cols=2, cellw=90, hl={"apple"}, note="red things")),
       "Careful: the cases must not overlap. Pick something that is either a fruit or red: the apple is in both lists."),
    Cf(v.calc(["3", "+", "2", "−", "1", "=", "4"], "overlap"), "3 + 2 would count the apple twice, so take it away once: 4 things.",
       ask="How could you split this into cases that don't overlap?"),
]
BOTH_STORY = [
    Cf(v.card(["case 1: 2 red AND 1 blue  →  multiply", "case 2: 1 red AND 2 blue  →  multiply", "case 1 OR case 2  →  add"], "both rules", W=440),
       "Most problems use both rules. Week 4's jersey problem: inside each case you choose first the reds, and then the blues (multiply); a team is either case 1 or case 2 (add)."),
    Cf(v.calc(["2C2 × 5", "+", "2 × 5C2", "=", "25"], "jerseys"), "With 2 red and 5 blue: 1 × 5 + 2 × 10 = 25."),
    Cf(v.calc(["3 × 2", "+", "4", "=", "10"], "outfit or dress"),
       "Another: wear either a shirt and pants (3 × 2 = 6 ways) or one of 4 dresses (4 ways): 6 + 4 = 10."),
]
WORDS = v.table(["you can say…", "it means", "so you…"],
                [["“first ___, and then ___”", "steps, one after another", "multiply"],
                 ["“___ and ___” (both happen)", "steps", "multiply"],
                 ["“either ___ or ___”", "cases, only one happens", "add"],
                 ["“at least one of each”", "split into cases", "add the cases"]])
