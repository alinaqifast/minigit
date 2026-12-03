CHAPTERS = []

# =====================================================================
CHAPTERS.append(dict(
    path="src/MergeSort.h",
    title="3.5 MergeSort.h — stable merge sort (sorted history display)",
    intro="""
**Concept — divide and conquer.** Merge sort sorts a list in three steps:

1. **Divide:** split the range into a left half and a right half.
2. **Conquer:** sort each half *recursively* (a one-item or empty range is already sorted — this is the **base case** that stops the recursion).
3. **Combine:** **merge** the two sorted halves into one sorted range by repeatedly taking the smaller front item.

```
[5 2 4 7 1 3]
 [5 2 4]   [7 1 3]
 [5] [2 4]  [7] [1 3]          ← keep splitting
 [5] [2][4] [7] [1][3]
 [5] [2 4]  [7] [1 3]          ← merge pairs
 [2 4 5]    [1 3 7]
 [1 2 3 4 5 7]                 ← final merge
```

**Cost.** The list is halved log₂ n times and every level does O(n) merging work, so the time is **O(n log n) in every case** (no bad inputs). It needs an **O(n) scratch array** for merging.

**Stable.** If two items are equal, merge sort keeps them in their original order. We need this: two commits may have the same timestamp.

**Where it is used.** (1) `log` sorts a temporary array of commit pointers by ID or by timestamp, ascending or descending. The linked list itself is never reordered, as the proposal states. (2) The list of file names in a folder is sorted alphabetically, and the file list of every commit is sorted before saving.

**The comparator.** Instead of hard-coding "<", the sort receives `less(x, y)`, a function that answers "must x come before y?". By passing different lambdas *(see 2.8)* the same code sorts ints, strings or commits, ascending or descending.
""",
    segments=[
        ("// MergeSort.h", "File comment."),
        ("#ifndef MERGESORT_H", "Include guard *(see 2.1)*."),
        ("#include <cstddef>", "`std::size_t`, and our own `DynArray`, because the sort works on `DynArray<T>`."),
        ("// Sorts the half-open range", """
**Signature of the recursive worker.**

* `template <typename T, typename Less>` – two blanks to fill: the element type and the comparator type. The compiler deduces both from the call, so callers never write them.
* `a` – the array being sorted, passed **by reference** (`&`) so changes are visible to the caller.
* `tmp` – scratch space as long as `a`, created once by the caller so we do not allocate in every recursive call.
* `[lo, hi)` is a **half-open range**: it includes index `lo` but *excludes* `hi`. Its length is simply `hi - lo`, and adjacent halves `[lo,mid)` and `[mid,hi)` never overlap.
"""),
        ("if (hi - lo < 2) return;", """
**Base case.** A range with 0 or 1 item is already sorted, so stop. Without this line the recursion would never end.
"""),
        ("std::size_t mid", """
**Divide.** `mid` is the split point; `lo + (hi - lo) / 2` is the safe way to compute the middle (it cannot overflow). The two recursive calls sort `[lo, mid)` and `[mid, hi)`. When both calls return, each half is sorted.
"""),
        ("std::size_t i = lo", """
**Merge, step 1: set up three indexes.** `i` walks the left half, `j` the right half, `k` is the next free place in `tmp`.

**Merge loop:** while *both* halves still have items, compare their current front items. If the right one is **strictly smaller** (`less(a[j], a[i])`), copy it to `tmp` and advance `j`; otherwise copy the left one and advance `i`. `tmp[k++] = a[j++]` means "copy, then move both counters on".

*Stability:* for equal items `less(a[j], a[i])` is false, so the **left** (earlier) item is taken first, and equal items keep their original order.
"""),
        ("while (i < mid) tmp[k++]", """
**Merge, step 2: leftovers.** When one half runs out, the rest of the other half is already sorted and larger than everything copied so far, so copy it as it is. Only one of these two loops actually has work to do.

**Merge, step 3:** copy `tmp[lo..hi)` back into `a[lo..hi)`, so the range is now sorted in place.
"""),
        ("// O(n log n) time", """
**The public function.** The caller just writes `mergeSort(array, comparator)`.

1. Create the scratch array `tmp`.
2. Fill it with `a.size()` default values (`T()` makes an empty `T`: `0` for numbers, `""` for strings, `nullptr` for pointers) so that `tmp[k]` is valid for every `k`.
3. Start the recursion on the whole range `[0, size)`.
"""),
        ("#endif", "End of include guard."),
    ],
    outro="""
### Summary of merge sort

| | |
|---|---|
| Time | **O(n log n)** best, average and worst |
| Extra space | **O(n)** (the `tmp` array) |
| Stable? | Yes |
| Recursion depth | about log₂ n |

**How `log` uses it** (see `Repository::log`): pointers to commits are copied into a `DynArray<Commit*>`; the comparator lambda decides ascending/descending and ID/timestamp; the sorted array is printed. If two timestamps are equal the comparator falls back to the commit ID, so the order is always well-defined.

**Likely viva questions**

* *Why merge sort and not quicksort?* Guaranteed O(n log n), stable, and easy to explain with recursion.
* *Why do you need extra memory?* Merging two sorted halves in place is awkward; a scratch array makes it simple.
* *Why is it stable?* On ties the merge takes from the left half first.
* *What is the base case?* A range of fewer than two items.
""",
))

# =====================================================================
CHAPTERS.append(dict(
    path="src/LCS.h",
    title="3.6 LCS.h — Longest Common Subsequence diff (dynamic programming)",
    intro="""
**The problem.** Given an *old* and a *new* version of a text file (as lists of lines), which lines were **removed** and which were **added**?

**Idea.** A **subsequence** keeps items in order but may skip some. The **Longest Common Subsequence (LCS)** of the two files is the longest list of lines that appears, in the same order, in both. Those lines are "unchanged". Every old line *not* in the LCS was removed; every new line not in the LCS was added.

Example: old = `A B C`, new = `A C D`. LCS = `A C` (length 2). `B` was removed, `D` was added.

**Dynamic programming (DP).** Solve small subproblems and store the answers in a table, so each is computed once. Let `t[i][j]` = length of the LCS of the **first i** old lines and the **first j** new lines.

* If the last lines match (`a[i-1] == b[j-1]`): `t[i][j] = t[i-1][j-1] + 1` (extend the best LCS of the shorter prefixes).
* Otherwise: `t[i][j] = max(t[i-1][j], t[i][j-1])` (drop one last line, keep the better result).
* Row 0 and column 0 are 0 (an empty prefix has nothing in common).

Table for old = `A B C`, new = `A C D`:

```
        ""  A  C  D        (columns = new lines)
   ""    0  0  0  0
   A     0  1  1  1
   B     0  1  1  1
   C     0  1  2  2        ← bottom-right = LCS length = 2
(rows = old lines)
```

**Reading the answer (backtracking).** Start at the bottom-right corner and walk back toward the top-left: a match → the line is unchanged, move diagonally; otherwise move toward the neighbour with the bigger value — moving left means a line was **added**, moving up means a line was **removed**. The steps come out in reverse order, so we reverse them at the end.

**Cost.** The table has (n+1)·(m+1) cells and each takes O(1): **O(n·m) time and O(n·m) space**.
""",
    segments=[
        ("// LCS.h", "File comment."),
        ("#ifndef LCS_H", "Include guard *(see 2.1)*."),
        ("#include <cstddef>", "`std::size_t`, `std::string` for lines, and our `DynArray`."),
        ("enum class DiffOp", """
`DiffOp` says what happened to a line: `Common` (unchanged), `Removed` (only in the old file) or `Added` (only in the new file). An `enum class` *(see 2.11)* is type-safe: you must write `DiffOp::Added`.
"""),
        ("struct DiffLine", """
One line of the result: what happened to it (`op`) plus its text.
"""),
        ("struct DiffResult", """
The complete answer:

* `lines` – the full edit script in file order (unchanged, removed and added lines);
* `lcsLength` – how many lines were unchanged;
* `added`, `removed` – counters used for the summary line. `= 0` gives them default starting values.
"""),
        ("// a = old version", """
**The function.** `inline` lets the definition sit in a header without causing "defined twice" link errors. Parameters are `const` references *(see 2.6)*: we only read the two files and avoid copying them.

`n` and `m` are the numbers of old and new lines. `cols = m + 1` is the table width (one extra column for the empty prefix).
"""),
        ("// t[i*cols + j]", """
**Create the table.** We use a *flat* one-dimensional `DynArray` of size (n+1)×(m+1) instead of an array of arrays. The cell for (row `i`, column `j`) sits at index `i*cols + j`. `assign(..., 0)` fills everything with 0, which also gives row 0 and column 0 their required zeros.
"""),
        ("for (std::size_t i = 1", """
**Fill the table** row by row, from top-left to bottom-right, so that the three neighbouring cells we need are already computed.

* Lines are compared with `a[i-1] == b[j-1]`: row `i` of the table refers to the *i*-th line, which has index `i-1` in the array (the table is one bigger than the files).
* **Match:** take the diagonal cell `(i-1, j-1)` and add 1.
* **No match:** take the larger of the cell above (`up`, skip an old line) and the cell to the left (`left`, skip a new line). The `?:` writes `max` by hand.

Two nested loops over n and m rows/columns → **O(n·m)**.
"""),
        ("// Walk back from the bottom-right", """
**Backtracking.** `i` and `j` start at the bottom-right corner `(n, m)`. We loop until we reach the top-left corner (both zero). Each iteration decides what happened to **one** line:

1. **Both current lines equal** → it is unchanged: record `Common`, move diagonally (`--i; --j`).
2. **Else if we can move left** (`j > 0`) *and* either the old file is used up (`i == 0`) or the left cell is at least as good as the cell above → the new line `b[j-1]` is **Added**; move left (`--j`).
3. **Otherwise** the old line `a[i-1]` is **Removed**; move up (`--i`).

When values tie we prefer "Added" while going backwards, which after reversing prints removed lines **before** added lines — the same style as real diff tools. We build the script in a temporary array `rev` because backtracking discovers it from the *end* of the files to the beginning. The loop makes at most n+m steps: O(n+m).
"""),
        ("DiffResult result;", """
**Build the final answer.**

* `lcsLength` is the bottom-right cell of the table.
* The `for` loop copies `rev` into `result.lines` **backwards** (`k` goes from `rev.size()` down to 1 and we read `rev[k-1]`), which puts the lines in normal file order. While copying, it counts the added and removed lines.
* The function returns `result` (moved out cheaply, *see* the move constructor in 3.1).
"""),
        ("#endif", "End of include guard."),
    ],
    outro="""
### Worked example (the same one the unit test checks)

old = `A, B, C`; new = `A, C, D`.

Backtracking from (3,3): `C`=`D`? no → compare cell left (value 2) with cell above (value 1): left is better → **Added D**, move to (3,2). Now `C`=`C` → **Common C**, move to (2,1). `B`≠`A`: left cell (2,0)=0, above cell (1,1)=1 → above is better → **Removed B**, move to (1,1). `A`=`A` → **Common A**. Reversed: `A` (common), `B` (removed), `C` (common), `D` (added).

### Summary

| | |
|---|---|
| Time | O(n·m) |
| Space | O(n·m) (the table) |
| Technique | Dynamic programming (bottom-up table) + backtracking |

**Likely viva questions**

* *What is the difference between a subsequence and a substring?* A subsequence may skip items; a substring must be contiguous.
* *Why dynamic programming and not recursion?* Plain recursion re-solves the same subproblems exponentially often; the table solves each once.
* *How do you find the actual lines, not just the length?* By backtracking through the table.
* *Why O(n·m) memory and could it be better?* We need the whole table for backtracking; Hirschberg's algorithm uses less, but is more complex.
* *Is this the same as Git's diff?* Git uses the faster Myers algorithm, but it solves the same problem.
""",
))
