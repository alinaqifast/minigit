CHAPTERS = []

S = "// ---------------------------------------------------------------- "

CHAPTERS.append(dict(
    path="src/Repository.cpp",
    title="3.10 Repository.cpp — every command, step by step",
    intro="""
This is the largest file. It is organised in sections, one per command, each marked with a long `// ------` comment. Before reading a section, re-read its command in Part 1. The data structures from 3.1–3.6 appear here in action:

* **linked list** → `loadCommits`, `commit`, `log`, `debug list`
* **hash table** → `loadCommits`, `commit` (insert); `find`, `restore`, `diff` (lookup)
* **stack** → `restore` (push), `rollback` (pop), `debug stack`
* **merge sort** → `commit` (sorting the file list), `log`
* **LCS** → `diff`
""",
    segments=[
        ("// Repository.cpp", "File comment."),
        ("#include \"Repository.h\"", "Our header first, then `<ctime>` (current time), `<iostream>` (printing with `cout`), and the helper modules `FileUtils`, `LCS` and `MergeSort`."),
        ("using std::cout;", "Shortcuts so we can write `cout` and `string` instead of `std::cout` and `std::string` *(see 2.2)*."),
        ("namespace {", """
An **anonymous namespace**: functions declared inside are private to this `.cpp` file. We use it for two tiny helpers that nobody else needs.
"""),
        ("bool contains(", """
**`contains`** — linear search: is `item` in the list? It checks each element in turn and returns `true` on the first match, otherwise `false` after the loop. O(n). Lists here are short (the files of a project), so a hash table would be overkill.
"""),
        ("string cleanMessage(", """
**`cleanMessage`** — tidy a commit message so it fits on **one line** of `metadata.txt`.

1. Copy the text, replacing every newline (`\\n` or `\\r`) by a space.
2. `find_first_not_of(' ')` finds the first non-space; if there is none the message was blank → return `""`.
3. `find_last_not_of(' ')` finds the last non-space; `substr(first, length)` cuts out the text without leading or trailing spaces.

Without this, a message containing a newline would corrupt the metadata format.
"""),
        ("}  // namespace", "End of the anonymous namespace."),
        (S + "setup", "## Section: setup, helpers and loading from disk"),
        ("Repository::Repository(", """
**Constructor.** Builds all path strings in the initialiser list, e.g. `metaDir_ = root/.minigit`, `commitsDir_ = metaDir_/commits`. Members are initialised in the order they are *declared* in the header, which is why `metaDir_` is ready before `commitsDir_` uses it.

The body: if a repository exists, `loadCommits()` rebuilds the in-memory linked list and hash table. This runs **every time the program starts**, which is how the history survives between runs.
"""),
        ("bool Repository::isRepo()", "A repository exists when the `.minigit` folder exists."),
        ("bool Repository::requireRepo()", """
Guard used at the start of every command except `init`: if there is no repository print a friendly error and return `false`; the command then returns 1 immediately.
"""),
        ("string Repository::commitDir(", "Path of one commit's folder: `.minigit/commits/<id>`. `std::to_string` converts the integer to text."),
        ("string Repository::rollbackStateDir(", "Path of one saved rollback state: `.minigit/rollback/<depth>`."),
        ("Commit* Repository::latest()", """
The newest commit = the **head** of the linked list (O(1)). `history_.head()` is a node pointer; if it is not null we return the address of the commit stored inside it. An empty history gives `nullptr`.
"""),
        ("Commit* Repository::lookup(", """
**Hash-table lookup.** `index_.find(id)` returns a pointer to the stored value, and the value itself is a `Commit*`, so `found` is a `Commit**` (pointer to a pointer). If it is null the ID is unknown → return `nullptr`; otherwise `*found` is the `Commit*`. Average O(1).
"""),
        ("DynArray<string> Repository::workingFiles()", """
List the files in the project folder (sorted), but keep only **visible** ones: names whose first character is not `.`. This hides `.minigit` and hidden files. (Only regular files are listed, so the `.minigit` folder would be skipped anyway.)
"""),
        ("// Commits are folders", """
**`loadCommits`** — the comment describes the on-disk format of `metadata.txt` (see 1.5).

The loop starts at ID 1 and continues while a folder `commits/<id>` exists, so it reads commits 1, 2, 3 … in order and stops at the first missing number.
"""),
        ("string text;", """
For each commit: read `metadata.txt` into `text` (stop if unreadable) and split it into lines. Fewer than 4 lines means an incomplete commit (for instance the program was interrupted): ignore it and stop, so a broken commit is never loaded.
"""),
        ("Commit c;", """
Fill a `Commit` record: the ID is the folder number; line 2 is converted to a number with `std::stoll` inside `try/catch` (if the text is corrupt, use 0 instead of crashing); line 3 is the message; lines 5 onwards are the file names (line 4, the count, is not needed because we simply read to the end).
"""),
        ("Commit* stored = history_.pushFront(c);", """
**Where the two data structures are filled.**

1. `pushFront(c)` — O(1) insertion at the head of the **linked list**. Because we load commits oldest → newest, the newest ends up at the head. It returns a pointer to the commit *inside the node*.
2. `index_.insert(std::to_string(id), stored)` — add **ID → pointer** to the **hash table**.
"""),
        ("void Repository::loadRollbackStack()", """
**Rebuild the rollback stack from disk.** Each saved state is a folder `rollback/1`, `rollback/2`, … Start with an empty stack. For each existing folder in order: create an empty `WorkState`, list the files in the folder, read each file's text into a `FileEntry` (name + content), add it to the state, and **push** the state on the stack. Folder 1 is pushed first, so it is at the bottom; the highest number ends up on top.
"""),
        ("void Repository::saveRollbackState(", """
**Write one state to disk** as the folder `rollback/<depth>`: create it, then write each file's content into it.
"""),
        ("void Repository::writeState(", "**Write a state into the project folder**, overwriting each file with the saved text. `rollback` uses this."),
        (S + "init", "## Section: init"),
        ("int Repository::init()", """
Refuse if already initialised (return 1). Otherwise create the three folders `commits`, `staging` and `rollback`. `makeDirs` also creates `.minigit` itself as the parent. The `||` chain stops at the first failure and reports an error. On success print a confirmation.
"""),
        (S + "add", "## Section: add"),
        ("bool Repository::addOne(", """
**Stage one file.** Four checks, each printing a message and returning `false` on failure:

1. `isSafeFilename` — a plain visible file name.
2. `readFile` — the file exists and can be read.
3. `looksBinary` — only text files are supported.
4. `writeFile` into `.minigit/staging/<name>` — the staged **copy**.

Staging copies the content *at that moment*, as Git does: if you edit the file afterwards, the staged copy stays as it was until you `add` again.
"""),
        ("int Repository::add(", """
**`add` command.** Needs a repository and at least one name (otherwise it prints the usage).

For each name: if it is `.`, stage every visible file in the folder; files that are binary (such as the compiled `minigit` program) are skipped silently so that `add .` stays usable. Otherwise stage that single file. `ok` remembers whether anything failed; the return value is 0 only if everything succeeded.
"""),
        (S + "commit", "## Section: commit — the most important command"),
        ("int Repository::commit(", """
**Start of `commit`.** After checking the repository, clean the message and demand it be non-empty.
"""),
        ("DynArray<string> staged = fu::listFiles(stagingDir_);", """
List the staged files. If there are none, report "Nothing to commit". `prev` is the latest existing commit (`nullptr` for the very first commit).
"""),
        ("Commit* prev = latest();", """
`prev` — the previous snapshot, needed for the full-snapshot rule.
"""),
        ("// Is any staged file", """
**Detect whether anything really changed.** For each staged file, read its text (`now`). It counts as a change if: there is no previous commit, **or** the file is new to the snapshot, **or** the previous copy cannot be read, **or** its text differs (`before != now`). The loop stops at the first difference (`&& !changed`). The `||` chain is evaluated left to right and stops early; the `readFile` call inside it fills `before` as a side effect when the earlier tests are false.
"""),
        ("if (!changed) {", """
If every staged file is identical to the last commit, do not create an empty commit: clear the staging area, print a message and return 1. (This is the "identical file versions" edge case from the proposal.)
"""),
        ("Commit c;", """
**Create the new commit record.** ID = previous ID + 1 (or 1). `std::time(nullptr)` gives the current time in seconds. Then create the folder `commits/<id>`.
"""),
        ("// Step 1", """
**Step 1 – start from the previous full snapshot.** Copy every file of the previous commit into the new folder and remember its name in `c.files`. This is why files you did not stage do not disappear from later commits.
"""),
        ("// Step 2", """
**Step 2 – overlay the staged files.** Copy each staged file into the new folder, **overwriting** an older copy of the same name. If it is a brand-new name add it to `c.files`. Then sort `c.files` alphabetically with **merge sort** so the metadata is in a predictable order.
"""),
        ("// Step 3", """
**Step 3 – write `metadata.txt` last.** Build the text exactly as in the format of 1.5: ID, timestamp, message, file count, then one file name per line (`+=` appends to a string, `"\\n"` ends a line). Writing it **last** is deliberate: `loadCommits` ignores folders without complete metadata, so a crash in the middle of a commit cannot leave a half-valid commit.
"""),
        ("// Step 4", """
**Step 4 – finish.** Delete the staged copies (the staging area is now empty). Then update the in-memory structures — `pushFront` into the **linked list** and `insert` into the **hash table** — so that later commands in the same run see the commit. Finally print a summary.
"""),
        (S + "log", "## Section: log"),
        ("int Repository::log(", """
If there are no commits print a message and succeed (return 0, because it is not an error).
"""),
        ("// Copy pointers into a temporary", """
**Make a temporary view.** Walk the linked list from the head (`n = n->next`) and push a **pointer** to each commit into a `DynArray<Commit*>`. Sorting this array leaves the real history untouched. The array initially holds newest → oldest.
"""),
        ("mergeSort(view,", """
**Sort with merge sort and a lambda comparator.** `[=]` copies `oldestFirst` and `byTime` into the lambda *(see 2.8)*. For two commits `x` and `y`:

* If sorting by time and the timestamps differ: oldest-first means "earlier time first", otherwise "later time first".
* Otherwise (sorting by ID, **or** equal timestamps) compare the IDs the same way. IDs are unique, so the order is always fully determined.
"""),
        ("for (std::size_t i = 0; i < view.size()", """
**Print** each commit: ID, formatted date, message and the number of files. `*view[i]` follows the pointer to the commit; the `const Commit&` is a read-only alias.
"""),
        (S + "status", "## Section: status"),
        ("int Repository::status()", """
Gather the information: the newest commit (`head`), the staged files and the visible working files. The four `...Out` arrays collect the text lines for each category.
"""),
        ("DynArray<string> stagedOut", """
Declares the four output lists (staged, modified, deleted, untracked).
"""),
        ("for (std::size_t i = 0; i < staged.size(); ++i) {", """
**Staged files.** A file is *tracked* if the last commit contains it; the label says "(modified)" for tracked files and "(new file)" otherwise. Then compare the staged copy with the file in the project folder: if they differ you edited it after staging, and we add a warning to the label.
"""),
        ("if (head != nullptr) {", """
**Modified and deleted files.** Only tracked files are examined (those in the last commit), and staged ones are skipped (`continue`; already reported). For each: if it is missing from the folder → **Deleted**; otherwise compare its content with the committed copy and if it differs → **Modified (not staged)**.
"""),
        ("for (std::size_t i = 0; i < work.size()", """
**Untracked files.** A working file that is neither in the last commit nor staged. The condition `!(head && contains(head->files, work[i]))` reads "not (there is a commit and it contains this file)".
"""),
        ("if (head) cout", """
**Print the report.** First line: the latest commit (or "No commits yet").
"""),
        ("struct Section", """
A small local `struct` pairs a heading with a pointer to its list, and an array of four sections lets one loop print all of them. Empty categories are skipped; if all four were empty (`any` is false) we print that the folder matches the last commit.
"""),
        (S + "find", "## Section: find"),
        ("int Repository::find(", """
**Look up a commit by ID using the hash table.** `lookup` returns the commit or `nullptr` (unknown ID, e.g. `99` or `abc` → error, return 1). Otherwise print its details and file list. The last line prints `index_.lastSteps()` — the number of chain nodes the lookup examined (usually 1) — plus the table's size and bucket count. It is the proof, for the demonstration, that the lookup did not scan the history.
"""),
        (S + "restore / rollback", "## Section: restore and rollback — the stack in action"),
        ("int Repository::restore(", """
**Start of `restore`.** Find the target commit with the hash table (error if unknown). `head` is the newest commit: the set of currently tracked files.
"""),
        ("// Save the current state", """
**Save the present state first.** Build a `WorkState` called `before` holding the *current* content of every tracked file that exists in the project folder (files are tracked in later commits too, so using the newest commit's list covers all of them). Then:

1. `loadRollbackStack()` – load the stack saved by earlier runs;
2. `rollbackStack_.push(before)` – **push** the new state (O(1) plus the copying cost);
3. `saveRollbackState(size, before)` – write it to `rollback/<size>` so it survives after this program run ends.
"""),
        ("for (std::size_t i = 0; i < target->files.size()", """
**Do the restore.** Copy every file of the target commit's snapshot over the file with the same name in the project folder. Files that exist only in a later commit are left alone (we never delete user files). Print a confirmation and a hint about `rollback`.
"""),
        ("int Repository::rollback()", """
**Undo the last restore.** Load the stack, remember its depth, **pop** the top state (if the stack is empty report it and return 1), write the state's files back into the project folder, and delete the folder `rollback/<depth>` so the disk matches the stack. Last restore undone first = LIFO.
"""),
        (S + "diff", "## Section: diff — LCS in action"),
        ("int Repository::diff(", """
**Check the inputs.** Look up both commits with the hash table; report the first unknown ID. Verify the file name is safe.
"""),
        ("string textA, textB;", """
**Read the file from each commit's folder.** If the file does not exist in a commit, say in which one. These are the error cases "file not in commit".
"""),
        ("DiffResult d =", """
**Compute the diff.** `splitLines` turns each text into a list of lines; `diffLines` (3.6) returns the edit script. If nothing was added or removed, print "Files are identical". Otherwise print a header (`---` old, `+++` new), then each line with a two-character prefix: `+ ` added, `- ` removed, two spaces unchanged. The conditional chain picks the prefix. Finally a summary using `d.added`, `d.removed` and `d.lcsLength`.
"""),
        (S + "debug", "## Section: debug — show the data structures during the demo"),
        ("int Repository::debug(", """
Extra command for the presentation.

* `debug list` walks the **linked list** and prints `[2] -> [1] -> null`.
* `debug hash` prints each **bucket** with the keys inside (using `keysInBucket`), so you can point at collisions and at the load.
* `debug stack` loads the **rollback stack** and prints every saved state from the top (`at(d)` looks `d` steps below the top).
* Anything else prints usage.
"""),
    ],
    outro="""
**Likely viva questions**

* *Walk me through `commit`.* (Use the four steps above.)
* *Why is the metadata written last?* So an interrupted commit is never loaded.
* *Why does `restore` save a state first?* So it can be undone with `rollback`.
* *How do the list and hash table avoid storing commits twice?* The table stores a pointer into the list's node.
* *Why is the stack stored on disk?* Each command is a new process; memory is lost.
""",
))
