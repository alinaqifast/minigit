
# PART 4 — FOLLOWING REAL COMMANDS THROUGH THE SYSTEM

## 4.1 `minigit commit "Second commit"` (repository already has commit 1)

1. `main` builds `Repository repo(cwd)`. The constructor sees `.minigit`, so `loadCommits()` reads `commits/1/metadata.txt` → one `Commit` → `history_.pushFront` → `index_.insert("1", ptr)`.
2. `main` sees `cmd == "commit"`, joins the words → `"Second commit"`, calls `repo.commit(...)`.
3. `commit` cleans the message, lists `staging/`, reads `prev` = latest (commit 1).
4. Staged text is compared with the commit-1 copy; a difference means we continue.
5. New ID = 2. Folder `commits/2` is created. Step 1 copies commit 1's files in; Step 2 overlays the staged ones; the file list is merge-sorted.
6. `commits/2/metadata.txt` is written; staging is emptied.
7. `pushFront` (list) + `insert` (hash table). Output: `[commit 2] Second commit`.
8. The program ends; memory is freed by the destructors; only the disk files remain.

## 4.2 `minigit restore 1` followed by `minigit rollback`

*restore:* load commits → `lookup("1")` through the hash table → read the current content of the tracked files into `before` → load the stack from `rollback/` (empty) → `push(before)` → write it to `rollback/1/` → copy commit 1's files over the working files.

*rollback (a new process):* load commits → `loadRollbackStack()` finds `rollback/1`, pushes it → `pop` returns it → files written back → folder `rollback/1` deleted. A second `rollback` finds no folder, so the stack is empty: "Nothing to roll back".

## 4.3 `minigit diff 1 2 notes.txt`

`lookup("1")`, `lookup("2")` → read `commits/1/notes.txt` and `commits/2/notes.txt` → `splitLines` each → `diffLines` builds the (n+1)×(m+1) table, backtracks, returns the script → lines are printed with `+`, `-` or two spaces.

## 4.4 `minigit log --oldest`

Walk the linked list head → tail copying pointers into an array (newest first) → `mergeSort` with a comparator "smaller ID first" → print. The list stays unchanged.

---

# PART 5 — REFERENCE

## 5.1 Complexity summary

| Operation | Structure / algorithm | Time | Extra space |
|---|---|---|---|
| Add commit to history | Linked list `pushFront` | O(1) | O(1) |
| Walk the history | Linked list traversal | O(n) | O(1) |
| Find commit by traversal | Linked list `findIf` | O(n) | O(1) |
| Find commit by ID | Hash table `find` | O(1) avg, O(n) worst | O(1) |
| Insert into hash table | `insert` | O(1) avg (amortised with rehash) | — |
| Save / undo a state | Stack `push`/`pop` | O(1) (+ copying file contents) | — |
| Compare two files | LCS dynamic programming | O(n·m) | O(n·m) |
| Sorted log | Merge sort | O(n log n) | O(n) |
| Append to `DynArray` | doubling array | amortised O(1) | — |

## 5.2 Checklist against the proposal

| Proposal item | Where it is |
|---|---|
| Initialize repository (`.minigit`, commits, staging) | `Repository::init` |
| Stage text files | `Repository::add`, `addOne` |
| Commit: ID, message, timestamp, **complete snapshot** | `Repository::commit` (steps 1-3) |
| History newest/oldest first | `Repository::log` + merge sort |
| Search commit by ID via lookup structure | `Repository::find` + `HashTable` |
| Status: untracked / staged / modified | `Repository::status` (also reports deleted) |
| Restore earlier commit | `Repository::restore` |
| Compare file between commits using LCS | `Repository::diff` + `LCS.h` |
| Stack of recent states, separate rollback | `Stack.h`, `restore`/`rollback` |
| Linked list / hash table (chaining) / stack / DP / merge sort, no std containers | `LinkedList.h`, `HashTable.h`, `Stack.h`, `LCS.h`, `MergeSort.h`, `DynArray.h` |
| Persistence; reload at start-up | `loadCommits`, rollback folders |
| Edge cases (empty repo, bad ID, unstaged file, identical versions, added/removed lines) | `tests/run_demo.sh` |
| Out of scope (branches, merge, stash, network, compression, binary, GUI) | not implemented; binary files are rejected |

**Where the standard library *is* used** (supporting techniques allowed by the proposal): `std::string`, `std::to_string`, file streams, `std::filesystem` (folders), `<ctime>` (time) and `<iostream>`. Only the tests use `std::vector`/`std::sort`, as a reference to check our own sort.

## 5.3 Limitations (be honest in the viva)

* Full snapshots use more disk space than Git's object sharing.
* Only plain files in the project folder (no sub-folders); only text files.
* `restore` does not delete files that exist only in later commits.
* Hash table lookup is O(n) in the theoretical worst case.
* LCS needs O(n·m) memory, so extremely large files would be slow.
* Not safe if two MiniGit processes run at the same time.

## 5.4 Suggested 5-minute demonstration

```bash
make
mkdir demo && cd demo && ../minigit init
printf 'one\ntwo\nthree\n' > notes.txt; printf 'hello\n' > main.txt
../minigit add .                       && ../minigit commit "First"
printf 'one\n2\nthree\nfour\n' > notes.txt
../minigit status                      # modified
../minigit add notes.txt               && ../minigit commit "Second"
../minigit log; ../minigit log --oldest
../minigit find 2                      # hash lookup
../minigit diff 1 2 notes.txt          # LCS
../minigit restore 1; cat notes.txt    # original is back
../minigit debug stack; ../minigit rollback; cat notes.txt
../minigit debug list; ../minigit debug hash
```

## 5.5 Viva question bank

1. **Why a linked list for history and not an array?** O(1) insertion at the head, no resizing; history is read newest-first.
2. **Why also a hash table?** Direct access by ID, O(1) average instead of O(n).
3. **What happens on a collision?** Entries share a bucket and form a chain.
4. **What is the load factor and what do you do when it is high?** entries/buckets; above 0.75 we double the buckets and rehash.
5. **Explain LCS.** Table of prefix answers; match → diagonal + 1, else max(up, left); backtrack to get the lines.
6. **Why is merge sort stable and O(n log n)?** Halving gives log n levels, merging each level is O(n); ties take the left item.
7. **Why a stack for rollback?** LIFO undo.
8. **How does data survive between runs?** Commits are folders with `metadata.txt`; the stack is `rollback/N` folders; start-up rebuilds the structures.
9. **Why are commits full snapshots?** Simple restore and no files vanish.
10. **How do you prevent writing outside the project?** `isSafeFilename`.
11. **Why `delete[]` vs `delete`?** `new[]` must be paired with `delete[]`.
12. **What is RAII?** Resources are released in destructors (memory, file streams).
13. **Why copy-and-swap?** Simple, exception-safe assignment without self-assignment bugs.
14. **What does `= delete` do on the copy constructor?** Makes copying a compile error, preventing double frees.

## 5.6 Glossary

* **Amortised O(1)** – O(1) on average over many operations, even if one occasionally costs more.
* **Bucket** – one slot of the hash table's array.
* **Chain** – the linked list of entries inside one bucket.
* **Commit** – a saved snapshot with an ID, message and time.
* **Collision** – two keys mapping to the same bucket.
* **Dynamic programming** – solving a problem by storing answers of smaller subproblems in a table.
* **Hash function** – turns a key into a number.
* **Head / top** – the first node of a list / the newest item of a stack.
* **LIFO** – last in, first out.
* **Load factor** – entries ÷ buckets.
* **LCS** – longest common subsequence.
* **Rehash** – rebuilding a hash table with more buckets.
* **Snapshot** – a full copy of all tracked files at one moment.
* **Staging area** – the waiting room of files for the next commit.
* **Stable sort** – keeps equal items in their original order.
* **Template** – a class/function blueprint parameterised by type.
* **Tracked / untracked** – included in the last commit / not included.
* **Working directory** – your project folder with the files you edit.
