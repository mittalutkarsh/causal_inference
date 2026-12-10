# Worked example: counting / choose function (AwesomeMath Level 1, week 4)

Use this as the model for what "one general method" looks like and how it is applied everywhere.

## The method (the plan)
1. **Tag every object** with a letter that says where it goes (T take / L leave, a team letter, R/U, a colour).
2. **Count with order, then remove the order** (the teacher's own wording, Example 1.2: "count with order: 7·6·5",
   then "3! arrangements of A, D, G"). Show the ordered count as a real step, not crossed out; then a bundle of one
   group's orders (ADG = AGD = DAG = …); then the division. It equals n! ÷ (each letter's repeats)!.
   Two separate words multiply; separate cases add.
3. **Look-alike groups?** (same size, no names) Write the groups as a word (pairs = A, trios = B → A A A B B) and divide by its repeats!.
4. **Check a tiny case** you can list.

Source of the idea: the teacher's own remark that 7!/(3!4!) "looks like 7 choose 3", plus the parent's own
"call the pair-groups A and the trio-groups B, then it's AAABB" insight. Parents' insights like that are gold:
adopt them and generalize them.

## Mapping table (every row brute-force verified)
| Problem | Tag word | Count | Look-alikes | Answer |
|---|---|---|---|---|
| choose 3 of 10 | TTT + 7 L | 10!/(3!7!) | no | 120 |
| teams of 5 and 4 from 9 | 5 X + 4 Y | 9!/(5!4!) | no (sizes differ) | 126 |
| two teams of 5 from 10 | 5 X + 5 Y | 252 | yes AA ÷2! | 126 |
| UUURRRR | UUURRRR | 7!/(3!4!) | no | 35 |
| grid paths | R/U word; checkpoint = two words × | | no | 35, 126, 4410 |
| three teams of 4 from 12 | 4X 4Y 4Z | 34,650 | yes AAA ÷3! | 5,775 |
| 3 pairs + 2 trios from 12 | aabbcc ddd eee | 1,663,200 | yes AAABB ÷(3!2!) | 138,600 |
| two 2B+2G committees | boys XXYYLL × girls XXYYLL | 90×90 | yes AA ÷2! | 4,050 |
| 5 jobs to 4 kids, all used | kid-letter word, one kid twice | 4 × 5!/2! | no (named kids) | 240 |
| cube segments | 2 T on 8 corners | 8!/(2!6!) | no | 28 |
| increasing/decreasing digits | T's on digits 1–9 / 0–9, cases + | 84+120 | no | 204 |
| 3 blocks no shared row/col (5×5) | rows TTTLL × columns 1 2 3 L L | 10×60 | no | 600 |
| coin stack | colour word × face word | 70×9 | no | 630 |

## Why the method works (the teacher's opening note)
"Rule of product creates order and treats objects as being distinct." So n! counts as if every tag were
different and in a line. Repeated tags aren't different → divide by each letter's repeats! (step 2).
Look-alike groups have no order → divide by the group word's repeats! (step 3). His recall example:
A, A, A, B, C → 5! = 120 treats the A's as distinct → 120 ÷ 3! = 20.

## Splitting into groups: the class way (Example 1.4)
Fill one group at a time from whoever is left: 9C4 × 5C3 × 2C2 = 126 × 10 × 1 = 1,260 (the last group takes
the rest, 2!/(2!·0!) = 1 because 0! = 1). Then write each choose as factorials: each bottom "left over" factorial
is the next top, so they cancel, leaving 9!/(4!·3!·2!) — "groups whose order is being removed". Draw it like
the board: fractions side by side, cancelled factorials struck in red, the result boxed (`visuals.cancel_chain`).
Every group-splitting worked answer shows this after "count with order, then remove the order".

## Look-alike groups: the class way (Example 1.5)
On the board: bag by bag gives 10C5 × 5C5 = 252; "Answer: 252?" is crossed out; the two pictures
(A–E | F–J and F–J | A–E) are circled together, "these arrangements are the same"; then 252 ÷ 2! = 126,
"remove order/distinction from the two bags". Step 3 of every look-alike worked answer shows these frames in
this order, then the group word (A A, A A A, A A A B B) and the division.

## Distinct or look-alike? (Example 1.4 vs 1.5)
A group is distinct if it has a different size (bags of 4, 3, 2) or a name (Red team, Bag 1). Only groups with the
same size and no name are look-alikes. The parent's own framing: "a bag of 4 and a bag of 3 is the distinct nature;
in the other problem the bags are said to be identical." Both examples' step 3 shows the two cases side by side.

## Shapes from lines: the class way (Problem 3.1)
Number the lines in two colours (diagonal 1–6 blue, horizontal 1–5 green). "A parallelogram is formed by two pairs of
opposite parallel lines." Diagonal pairs 6C2 = 6·5/2 = 15; horizontal pairs 5C2 = 5·4/2 = 10; 15 · 10 = 150. Use the
teacher's names ("diagonal pairs", "horizontal pairs") and colours rather than generic T/L wording.

## Working backwards from a count (Problem 3.3)
When the count is given and the sizes are unknown: name the unknowns (r, b); split "at least one of each" into its cases
(2R+1B, 1R+2B) and add; write each case with choose; ×2 to clear the ÷2 and factor out the shared r·b to get
rb(r+b−2) = 50; then "b and r are positive integers", so r and b are factors of 50 — try factor pairs from the smallest
(1 × 2) up in a table. Explain *why* each move is made, not just what it is.

## Lessons from building it
- When the parent shares slide captures of a worked example, rebuild that example's frames to match the
  teacher's board (same steps, same words, same cancellation marks) and reuse the pattern on every problem
  of that type.
- The parent preferred the teacher's verbiage "count with order, then remove the order" over presenting the ordered
  count as a crossed-out wrong answer. Use the teacher's words for the method's steps wherever they exist.
- The teacher's opening note was quoted but buried at first; the parent pointed out it is the foundation.
  Put the opening principle first, as a picture, in the first concept and the plan story.
- The first build used a 7-question "build and multiply / twins / divide" plan with problem-specific tricks.
  The parent couldn't explain Problem 9's ÷12 or Problem 11's 240 from it. Rebuilding around one method fixed it.
- When a parent asks "why X and not Y?", answer with a tiny case they can list (5 kids pair+trio = 10, no
  division; 4 kids two pairs = 6 words → 3), then connect to the method.
- Every worked answer is generated from a short spec (`src/tagstories.py`) through one generator
  (`src/method.py`), so all stories share the same pictures.
