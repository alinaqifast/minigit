# MiniGit Lite — The Complete Learning Manual

*Course: Data Structures and Algorithms · Language: C++17*
*Team: Ali Naqi (25K-0989), Moawiz Ahmed (25K-0518), Wajih Haider Zaidi (25K-0797)*

---

## How to use this manual

This manual teaches you the whole project, so that you can **run it, change it, and explain every part of it** to an instructor. It is organised so that you can read it from top to bottom like a book.

1. **Part 1 – The big picture.** What the program does, how the pieces fit, and how data is stored on disk.
2. **Part 2 – C++ toolkit.** A short course in the C++ features the code relies on (templates, pointers, `new`/`delete`, copy rules, lambdas, `std::string`, `std::filesystem`). Read this first if any syntax in Part 3 looks strange.
3. **Part 3 – The code, file by file.** Every source file is printed in full, split into small blocks. Each block has its **real line numbers** and is followed by an explanation of what each line does and *why* it is written that way. The five data-structure/algorithm modules come first because everything else is built on them.
4. **Part 4 – Following real commands through the system.** Traces that show exactly which functions run and which files change for each command.
5. **Part 5 – Complexity, proposal checklist, viva questions, glossary.**

> **Tip for studying.** Open the source file next to this manual. Read a block, cover the explanation, and try to say aloud what the block does. Then uncover the explanation and compare. That is the fastest way to be able to *explain* the project rather than just recognise it.

The code in this manual is not retyped: it is copied automatically from the real source files, so what you read here is exactly what runs.

---

# PART 1 — THE BIG PICTURE

## 1.1 What is MiniGit Lite?

MiniGit Lite is a small command-line program that keeps **versions of text files**, like a very simple version of Git. You can:

| Command | What it does |
|---|---|
| `minigit init` | Turn the current folder into a repository (creates a hidden `.minigit` folder). |
| `minigit add notes.txt` | Put a copy of the file in the *staging area* (a waiting room for the next commit). |
| `minigit commit "message"` | Save a *snapshot* of all tracked files as a numbered commit. |
| `minigit log` | Show the history of commits. |
| `minigit status` | Show which files are staged, modified, deleted or untracked. |
| `minigit find 2` | Look up commit number 2 quickly. |
| `minigit diff 1 2 notes.txt` | Show which lines of one file were added/removed between two commits. |
| `minigit restore 1` | Put the files from commit 1 back into your folder. |
| `minigit rollback` | Undo the most recent `restore`. |
| `minigit debug list|hash|stack` | (Extra) Print the internal data structures, useful for demos. |

The point of the project is **not** to beat Git. It is to show five important DSA ideas working inside a real application:

| # | DSA concept | Where it is used in MiniGit Lite | File |
|---|---|---|---|
| 1 | **Singly linked list** | Stores the commit history (newest at the head) | `LinkedList.h` |
| 2 | **Hash table (separate chaining)** | Finds a commit by its ID without scanning the list | `HashTable.h` |
| 3 | **Stack** | Remembers states so `rollback` can undo a `restore` | `Stack.h` |
| 4 | **Dynamic programming (LCS)** | `diff` finds added/removed lines | `LCS.h` |
| 5 | **Merge sort** | Orders commits for `log`; sorts file names | `MergeSort.h` |

A sixth helper, `DynArray.h`, is our own growable array. We wrote it because the proposal says we must not use `std::vector` for the core DSA parts.

## 1.2 The four layers

```
 ┌───────────────────────────────────────────────────────────┐
 │ 1. COMMAND-LINE LAYER        main.cpp                     │
 │    reads argv ("commit", "hello") and picks a command      │
 ├───────────────────────────────────────────────────────────┤
 │ 2. CORE LOGIC LAYER          Repository.h / Repository.cpp│
 │    init, add, commit, log, status, find, restore, diff…    │
 ├──────────────────────────────┬────────────────────────────┤
 │ 3. DATA STRUCTURES           │ 4. FILE STORAGE LAYER      │
 │    DynArray   LinkedList     │    FileUtils.h/.cpp        │
 │    HashTable  Stack          │    read/write/copy files,  │
 │    MergeSort  LCS            │    list folders, split     │
 │    (all hand-written)        │    text into lines         │
 └──────────────────────────────┴────────────────────────────┘
```

Rule of thumb: **upper layers call lower layers, never the reverse.** `main.cpp` knows about `Repository`; `Repository` knows about the data structures and `FileUtils`; the data structures know about nothing except each other (`HashTable` uses `DynArray`). That is why each module can be tested on its own (`tests/test_dsa.cpp`).

## 1.3 Folder layout of the project

```
minigit_lite/
├── Makefile              build + test commands
├── MANUAL.md / .docx     this manual
├── src/
│   ├── DynArray.h        growable array (template)
│   ├── LinkedList.h      singly linked list (template)
│   ├── HashTable.h       hash table with chaining (template)
│   ├── Stack.h           linked stack (template)
│   ├── MergeSort.h       merge sort (template function)
│   ├── LCS.h             LCS-based diff
│   ├── FileUtils.h/.cpp  file helpers
│   ├── Repository.h/.cpp all commands
│   └── main.cpp          command-line entry point
└── tests/
    ├── test_dsa.cpp      unit tests for every data structure
    └── run_demo.sh       end-to-end test = the demo scenario from the proposal
```

Why are the data structures `.h` files only? Because they are **templates** (`template <typename T>`): the compiler generates the real code when you use them with a concrete type (e.g. `DynArray<std::string>`), so the whole definition must be visible in the header.

## 1.4 How to build and run

```bash
make            # builds ./minigit and ./test_dsa  (needs g++ with C++17)
make test       # runs the unit tests, then the full end-to-end scenario
```

Using it on your own files:

```bash
mkdir demo && cd demo
../minigit init
echo "hello" > a.txt
../minigit add a.txt
../minigit commit "first version"
../minigit log
```

`minigit` always works on **the folder you are standing in** (the current working directory).

## 1.5 What is stored on disk?

Every command is a *separate run* of the program, so anything that must survive has to be written to disk. After `init`, two commits and one `restore` the folder looks like this:

```
project/
├── a.txt, notes.txt            ← your normal working files
└── .minigit/
    ├── commits/
    │   ├── 1/
    │   │   ├── metadata.txt    ← id, timestamp, message, file list
    │   │   ├── a.txt           ← full copy of a.txt at commit 1
    │   │   └── notes.txt       ← full copy of notes.txt at commit 1
    │   └── 2/
    │       ├── metadata.txt
    │       ├── a.txt           ← complete snapshot again (not just changes)
    │       └── notes.txt
    ├── staging/                ← copies of files waiting for the next commit
    └── rollback/
        └── 1/                  ← saved state #1 of the rollback stack
            ├── a.txt
            └── notes.txt
```

`metadata.txt` is a plain text file with this exact format:

```
2                       ← line 1: commit ID
1763890000              ← line 2: timestamp (seconds since 1970-01-01, "Unix time")
Second commit           ← line 3: message
2                       ← line 4: how many files are in the snapshot
a.txt                   ← lines 5..: the file names
notes.txt
```

**Full snapshots.** Each commit folder contains *every* tracked file, not only the changed ones. Real Git is cleverer (it shares identical data), but full snapshots make `restore` trivial: just copy the files back. When a new commit is created, the program starts from the previous snapshot and overlays the staged files on top, so unchanged files never "disappear".

**On start-up** the program reads `commits/1`, `commits/2`, … in order, and for every commit it (a) inserts a node into the linked list and (b) inserts an entry into the hash table. So the in-memory structures are *rebuilt from disk each run*.

## 1.6 Key design decisions (good viva answers)

* **Why a linked list for commits?** Commits are always added at one end and mostly read from newest to oldest. Insert-at-head is O(1) and needs no resizing.
* **Why also a hash table?** Finding commit #57 in a linked list means walking up to 57 nodes (O(n)). The hash table jumps to the right bucket in about one step (O(1) on average).
* **Why a stack for rollback?** "Undo the *most recent* thing" is exactly last-in-first-out.
* **Why LCS for diff?** The longest common subsequence of two files' lines is the biggest set of lines that stayed the same, in order. Everything else was removed or added.
* **Why merge sort?** It is O(n log n) in every case and **stable** (equal elements keep their order), which matters when two commits have the same timestamp.
* **Why a rollback stack saved on disk?** Each command is a new process; in-memory data disappears when the command ends. So the stack is mirrored in `.minigit/rollback/N/` folders and reloaded when needed.

---

# PART 2 — C++ TOOLKIT (read before Part 3)

This part explains each C++ feature **once**. In Part 3 we refer back to it with the tag *(see 2.x)*.

## 2.1 Header files, `#include`, and include guards

```cpp
#ifndef DYNARRAY_H
#define DYNARRAY_H
 ...code...
#endif
```

A `.h` file may be included by many other files, and one file may include it twice indirectly. If its contents were compiled twice, you would get "already defined" errors. The three lines above are an **include guard**: the first time the file is seen, `DYNARRAY_H` is not defined, so the body is compiled and the name is defined; afterwards the body is skipped.

* `#include <name>` = a library header (standard library).
* `#include "name.h"` = one of our own headers.

## 2.2 Namespaces and `std::`

Names from the standard library live in the namespace `std`, so we write `std::string`, `std::size_t`, `std::cout`. `using std::cout;` (as in `Repository.cpp`) lets us write `cout` alone. We also made our own namespace `fu` ("file utilities") so that `fu::readFile` can never be confused with some other function called `readFile`.

## 2.3 Pointers, `new`, `delete`, `nullptr`

* A **pointer** (`T* p`) holds the *memory address* of a `T`.
* `new Node(...)` allocates a `Node` on the **heap** (memory that lives until we free it) and returns its address.
* `delete p;` frees one object. `new T[n]` allocates an array of `n` objects, and **must** be freed with `delete[]`.
* `nullptr` means "points to nothing". Checking `if (p != nullptr)` before using a pointer prevents crashes.
* `p->member` is shorthand for `(*p).member`: "go to the object `p` points to and take its member".
* `&x` = "address of x". `*p` = "the thing p points to".

A **memory leak** is heap memory that is never freed. Each of our data structures frees its memory in its **destructor**.

## 2.4 Classes, constructors, destructors, member initialiser lists

```cpp
class Stack {
public:
    Stack() : top_(nullptr), size_(0) {}   // constructor
    ~Stack() { clear(); }                  // destructor
private:
    Node* top_;
};
```

* The **constructor** runs when an object is created. The part after the colon (`: top_(nullptr), size_(0)`) is the **member initialiser list**: it sets the members *before* the body runs.
* The **destructor** (`~Stack`) runs automatically when the object goes out of scope. We use it to free heap memory. This idea — *an object owns a resource and releases it in its destructor* — is called **RAII**.
* `public:` members can be used by anyone; `private:` members only by the class itself. Names ending in `_` (like `top_`) are our convention for private data members.
* `const` after a member function (`size() const`) promises that the function does not change the object.

## 2.5 Copying: the Rule of Three/Five

If a class owns heap memory and you copy it with the default copy, both copies point to the **same** memory, and both destructors will `delete` it → crash (double free). So classes that own memory must define how copying works:

* **Copy constructor** `DynArray(const DynArray& other)` – builds a new object as a deep copy.
* **Copy assignment** `operator=` – replaces an existing object's contents with a copy.
* **Destructor** – frees memory.
* **Move constructor** `DynArray(DynArray&& other)` – *steals* the memory of a temporary object instead of copying (cheap).

For classes that cannot sensibly be copied (linked list, stack, hash table) we write `= delete;`, which makes the compiler refuse any attempt to copy them. That is safer than a half-correct copy.

## 2.6 References and `const`

`const std::string& name` means "a read-only **reference** to a string". A reference is another name for an existing object, so **no copy** is made (copying strings is slow). `std::string& out` (without `const`) is an **output parameter**: the function writes its result into the caller's variable. `readFile(path, content)` uses this to return both "did it work?" (the `bool`) and the text (`content`).

## 2.7 Templates

```cpp
template <typename T>
class DynArray { ... };
```

A template is a blueprint. `DynArray<int>` and `DynArray<std::string>` are two different classes generated from it, so we write the code once for any element type `T`. Function templates (like `mergeSort`) work the same way; the compiler deduces `T` from the arguments.

## 2.8 Lambdas (small unnamed functions)

```cpp
[](const std::string& x, const std::string& y) { return x < y; }
```

A **lambda** is a function written inline. The square brackets `[]` are the *capture list*: `[]` captures nothing, `[=]` copies the surrounding variables into the lambda. We pass lambdas to `mergeSort` to say *how* to compare two elements, so the same sort works for numbers, strings, or commits.

## 2.9 `std::string` and `std::size_t`

`std::string` is the standard text type (we are allowed to use strings; the proposal restricts only the core containers). `std::size_t` is an unsigned integer type that holds sizes and indexes. Because it is **unsigned**, `0 - 1` becomes a huge number instead of `-1`, which is why loops that count down use the pattern `for (k = n; k > 0; --k)` and access `a[k-1]`.

## 2.10 Files: `<fstream>` and `<filesystem>`

* `std::ifstream` reads a file, `std::ofstream` writes one. `std::ios::binary` stops Windows from altering line endings so a copy is byte-for-byte identical.
* `std::filesystem` (C++17), written `fs::`, creates folders, lists folders, deletes files, and checks existence. Functions take an `std::error_code ec` so that failure returns an error instead of throwing an exception.

## 2.11 `struct`, `enum class`, `typedef`

* `struct` is a class whose members are public by default; we use it for plain bundles of data (`Commit`, `FileEntry`, `DiffLine`).
* `enum class DiffOp { Common, Removed, Added };` is a type that can only hold one of those three named values.
* `typedef DynArray<FileEntry> WorkState;` gives a type a shorter name.

## 2.12 `static_cast`, `try/catch`, `argc/argv`

* `static_cast<long long>(x)` converts between types explicitly.
* `try { ... } catch (...) { ... }` runs code that may throw an exception and handles the failure.
* `int main(int argc, char* argv[])`: `argc` is the number of words typed on the command line and `argv[i]` is word number *i*. For `minigit commit hello` → `argv[0]="minigit"`, `argv[1]="commit"`, `argv[2]="hello"`.

---

# PART 3 — THE CODE, FILE BY FILE

How to read this part: each block shows **real line numbers** from the file. Below it, an explanation tells you what the lines do. Big-O costs are used throughout: *O(1)* = constant time, *O(n)* = proportional to the number of items, *O(n log n)*, *O(n·m)*.

