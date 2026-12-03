CHAPTERS = []

CHAPTERS.append(dict(
    path="src/Repository.h",
    title="3.9 Repository.h — the core logic layer (class declaration)",
    intro="""
`Repository` is the **brain** of the program. It owns the data structures (list, hash table, stack) and offers **one public method per command**. `main.cpp` only parses the words typed by the user and calls one of these methods. Every command method returns an `int`: **0 for success, 1 for an error**; this becomes the program's *exit code* (shell scripts can test it).

Read this header first: it is the table of contents of `Repository.cpp`.
""",
    segments=[
        ("// Repository.h", "File comment."),
        ("#ifndef REPOSITORY_H", "Include guard *(see 2.1)*."),
        ("#include <string>", """
Includes everything the declaration needs: `std::string`, our `DynArray`, `HashTable`, `SinglyLinkedList` and `Stack`. Notice that `Repository.h` shows the whole structure of the system at one glance.
"""),
        ("struct Commit {", """
**`Commit` — the record stored in the linked list and pointed to by the hash table.**

* `id` – 1, 2, 3 … (`= 0` is a default value).
* `timestamp` – creation time in seconds since 1970 (`long long` is big enough for any date).
* `message` – the user's text.
* `files` – a list of the *names* of every file in this commit's snapshot (not their contents; the contents live on disk in `.minigit/commits/<id>/`).
"""),
        ("struct FileEntry {", """
**`FileEntry`** = one file kept in memory: its name and its complete text.
"""),
        ("typedef DynArray<FileEntry> WorkState;", """
**`WorkState`** = a snapshot of the working files at one moment = an array of `FileEntry`. This is the type of **one item on the rollback stack**. (`typedef` just creates a short alias *(see 2.11)*.)
"""),
        ("class Repository {", """
Start of the class. `explicit Repository(const std::string& rootDir);` is the constructor: it receives the project folder (the current directory) and, if a repository exists there, loads its commits.
"""),
        ("int init();", """
**The public interface — one method per command:**

| Method | Command |
|---|---|
| `init()` | `init` |
| `add(names)` | `add a.txt b.txt` (a *list* of names) |
| `commit(message)` | `commit "text"` |
| `log(oldestFirst, byTime)` | `log [--oldest] [--by-time]` |
| `status()` | `status` |
| `find(id)` | `find 2` |
| `restore(id)` | `restore 1` |
| `diff(id1, id2, filename)` | `diff 1 2 a.txt` |
| `rollback()` | `rollback` |
| `debug(what)` | `debug list|hash|stack` |
"""),
        ("private:", """
**Private helper functions** (only `Repository` itself calls them):

* `isRepo()` / `requireRepo()` – is there a `.minigit` folder? (`requireRepo` also prints the error message.)
* `loadCommits()` – rebuild list + hash table from disk.
* `loadRollbackStack()`, `saveRollbackState()`, `writeState()` – move the rollback stack to/from disk and write a saved state back into the working folder.
* `latest()` – the newest commit (or `nullptr`); `lookup(id)` – hash-table search.
* `addOne(name)` – stage a single file; `workingFiles()` – list the visible files in the project folder.
* `commitDir(id)` / `rollbackStateDir(depth)` – build the folder paths.
"""),
        ("std::string root_;", """
**Data members.** Five path strings: the project folder and the four folders inside `.minigit` (`metaDir_`, `commitsDir_`, `stagingDir_`, `rollbackDir_`). Then the three data structures:

* `history_` – the **linked list**, newest commit at the head;
* `index_` – the **hash table**: ID string → `Commit*` (a pointer into the list's nodes, so no commit is stored twice);
* `rollbackStack_` – the **stack** of saved `WorkState`s. It is *empty until needed*: only `restore`, `rollback` and `debug stack` call `loadRollbackStack()`.
"""),
        ("#endif", "End of the include guard."),
    ],
))
