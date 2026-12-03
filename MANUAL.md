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


## 3.1 DynArray.h — a growable array (our own `std::vector`)

*File: `src/DynArray.h` — 78 lines*

**Concept.** An *array* stores items side by side in memory, which makes `a[i]` instant (O(1)). Its weakness is that its size is fixed when it is created. A **dynamic array** fixes this: it keeps a block of memory with some *capacity*, and when the block is full it allocates a block **twice as big**, copies everything across, and frees the old block.

**Why doubling?** If the array grew by one slot each time, adding *n* items would copy 1+2+3+…+n = O(n²) items. With doubling the copies are n/2 + n/4 + … ≈ n in total, so `push_back` costs **amortised O(1)**: usually O(1), occasionally O(n), but O(1) on average.

**Where it is used.** Everywhere a list of "some number of things" is needed: lines of a file, file names in a folder, the files in a commit, the temporary list that `log` sorts, the LCS table, the contents of a rollback state.

Three numbers describe the object: `data_` (pointer to the block), `size_` (how many items are really stored) and `cap_` (how many fit before growing). Always `size_ <= cap_`.

**Line 1**

```cpp
 1 | // DynArray.h - a hand-written growable array (our own tiny std::vector).
```

A comment naming the file. Comments (`//`) are ignored by the compiler and exist only for humans.

**Lines 2–3**

```cpp
 2 | #ifndef DYNARRAY_H
 3 | #define DYNARRAY_H
```

The **include guard** *(see 2.1)*: compile this file's contents only once per program, even if several files include it.

**Lines 5–7**

```cpp
 5 | #include <cstddef>
 6 | #include <stdexcept>
 7 | #include <utility>
```

* `<cstddef>` provides `std::size_t`, the unsigned type for sizes and indexes *(see 2.9)*.
* `<stdexcept>` provides `std::out_of_range`, the exception we throw for a bad index.
* `<utility>` provides `std::move` and `std::swap`.

**Lines 9–11**

```cpp
 9 | template <typename T>
10 | class DynArray {
11 | public:
```

`template <typename T>` turns the class into a blueprint *(see 2.7)*: `T` is a placeholder for "whatever type the array holds". `class DynArray {` starts the class and `public:` says the following members are the interface that other code may use.

**Line 12**

```cpp
12 |     DynArray() : data_(nullptr), size_(0), cap_(0) {}
```

**Default constructor.** Creates an empty array: no memory yet (`nullptr`), no items (`size_ = 0`), no capacity (`cap_ = 0`). The empty `{}` body is fine because the initialiser list did all the work *(see 2.4)*. Creating an empty array costs nothing, which is good because we create many.

**Lines 14–18**

```cpp
14 |     DynArray(const DynArray& other) : data_(nullptr), size_(0), cap_(0) {
15 |         reserve(other.size_);
16 |         for (std::size_t i = 0; i < other.size_; ++i) data_[i] = other.data_[i];
17 |         size_ = other.size_;
18 |     }
```

**Copy constructor** — makes a *deep copy* (Rule of Three, *see 2.5*).

1. Start as an empty array (line 14).
2. `reserve(other.size_)` allocates exactly enough room for the items to be copied.
3. The loop copies each item **by value** with `=` into our own new memory. For `std::string` this makes independent strings.
4. Finally `size_` is set. We set it *after* copying so the object is never in a half-valid state.

Without this function, `DynArray<int> b = a;` would copy only the pointer; both arrays would share memory and the second destructor would crash with a double free.

**Lines 20–25**

```cpp
20 |     DynArray(DynArray&& other) noexcept
21 |         : data_(other.data_), size_(other.size_), cap_(other.cap_) {
22 |         other.data_ = nullptr;
23 |         other.size_ = 0;
24 |         other.cap_ = 0;
25 |     }
```

**Move constructor** — used when the source is a temporary that is about to die (for example, when a function *returns* a `DynArray`, like `listFiles` does). Instead of copying every item we *steal* the pointer and sizes (line 21), then reset the source to the empty state (lines 22-24) so that its destructor frees nothing. `noexcept` promises it never throws, which lets the compiler use it freely. Cost: **O(1)** instead of O(n).

**Lines 27–32**

```cpp
27 |     DynArray& operator=(DynArray other) noexcept {  // copy-and-swap
28 |         std::swap(data_, other.data_);
29 |         std::swap(size_, other.size_);
30 |         std::swap(cap_, other.cap_);
31 |         return *this;
32 |     }
```

**Assignment operator** using the *copy-and-swap* idiom.

The parameter `other` is taken **by value**, so C++ makes the copy (or move) for us before the function even starts. Then we simply `swap` our three members with the copy's. When the function ends, `other` (which now owns our *old* memory) is destroyed and frees it. Benefits: no special case for `a = a`, no leaks, and it is only five lines. `return *this;` returns the object itself so that `a = b = c` works.

**Line 34**

```cpp
34 |     ~DynArray() { delete[] data_; }
```

**Destructor.** Runs when the array goes out of scope and frees the block with `delete[]` *(see 2.3)*. If `data_` is `nullptr` (an array that never held anything), `delete[] nullptr` is safe and does nothing. Note that we free the *memory block*, not each item individually: `delete[]` also runs each item's destructor, so strings inside free their own text.

**Lines 36–40**

```cpp
36 |     void push_back(const T& value) {
37 |         T copy = value;  // value might live inside this array; copy before growing
38 |         if (size_ == cap_) reserve(cap_ == 0 ? 4 : cap_ * 2);
39 |         data_[size_++] = std::move(copy);
40 |     }
```

**Append an item at the end.** Amortised O(1).

* Line 37: take a **copy** of `value` first. Why? Imagine `a.push_back(a[0])`: `value` is a reference *into this very array*. If we grow the array first, the old block is freed and `value` would point to freed memory. Copying first makes this safe (the unit test `a.push_back(a[0])` checks it).
* Line 38: if the array is full (`size_ == cap_`), grow. The first growth goes to 4; afterwards the capacity doubles (`cap_ * 2`). The `? :` is the conditional operator: `condition ? valueIfTrue : valueIfFalse`.
* Line 39: place the item in the next free slot and then increase `size_` (`size_++` uses the old value as index, then adds 1). `std::move` hands over the string's internal text instead of copying it again.

**Lines 42–49**

```cpp
42 |     void reserve(std::size_t newCap) {
43 |         if (newCap <= cap_) return;
44 |         T* fresh = new T[newCap];
45 |         for (std::size_t i = 0; i < size_; ++i) fresh[i] = std::move(data_[i]);
46 |         delete[] data_;
47 |         data_ = fresh;
48 |         cap_ = newCap;
49 |     }
```

**Make sure there is room for at least `newCap` items.**

* Line 43: if the capacity is already enough, do nothing.
* Line 44: allocate a new block of `newCap` items with `new T[newCap]`. Each item is default-constructed (empty string, 0 …), which is why `T` must have a default constructor.
* Line 45: move the existing items into the new block (O(size)).
* Lines 46-48: free the old block, point to the new one, record the new capacity.

**Lines 51–56**

```cpp
51 |     void assign(std::size_t count, const T& value) {
52 |         clear();
53 |         reserve(count);
54 |         for (std::size_t i = 0; i < count; ++i) data_[i] = value;
55 |         size_ = count;
56 |     }
```

**Fill the array with `count` copies of `value`.** We use it to create the LCS table of zeros (`t.assign((n+1)*cols, 0)`) and the scratch array of merge sort. It first empties the array (`clear`), reserves space, writes `value` into each slot, and finally sets the size.

**Line 58**

```cpp
58 |     void clear() { size_ = 0; }
```

**Remove all items** by setting `size_` to 0. The memory is kept (capacity unchanged) so refilling the array needs no new allocation. This is O(1).

**Lines 60–67**

```cpp
60 |     T& operator[](std::size_t i) {
61 |         if (i >= size_) throw std::out_of_range("DynArray index out of range");
62 |         return data_[i];
63 |     }
64 |     const T& operator[](std::size_t i) const {
65 |         if (i >= size_) throw std::out_of_range("DynArray index out of range");
66 |         return data_[i];
67 |     }
```

**Index operator** so we can write `a[i]`. Two versions:

* The **non-const** version returns `T&` (a reference), which allows `a[i] = 5;` to modify the element.
* The **const** version is used when the array is read-only (e.g. a `const DynArray&` parameter) and returns a `const T&`.

Both first **check the bound**: if `i >= size_` they `throw std::out_of_range`. Unlike a raw C array, a bad index gives a clear error instead of silent memory corruption. Because `i` is unsigned, a "negative" index becomes a huge number and is caught as well.

**Lines 69–70**

```cpp
69 |     std::size_t size() const { return size_; }
70 |     bool empty() const { return size_ == 0; }
```

`size()` returns how many items are stored; `empty()` is true when there are none. Both are `const` (they do not change the array) and O(1).

**Lines 72–76**

```cpp
72 | private:
73 |     T* data_;
74 |     std::size_t size_;
75 |     std::size_t cap_;
76 | };
```

The **private data**: only the class's own functions may touch these three members. Hiding them (*encapsulation*) means outsiders cannot break the rule `size_ <= cap_`.

**Line 78**

```cpp
78 | #endif
```

Ends the include guard started on line 2.

### Summary of `DynArray`

| Operation | Cost |
|---|---|
| `a[i]` | O(1) |
| `push_back` | amortised O(1) (O(n) when it must grow) |
| `reserve`, copy constructor | O(n) |
| `clear`, `size`, `empty`, move | O(1) |

**Likely viva questions**

* *Why not use `std::vector`?* The project rule is to implement the core data structures ourselves.
* *Why double the capacity?* To make appending amortised O(1).
* *What is the danger of the default copy?* Two objects would own the same memory → double free.


---

## 3.2 LinkedList.h — singly linked list (commit history)

*File: `src/LinkedList.h` — 54 lines*

**Concept.** A linked list is a chain of **nodes**. Each node holds one value and a pointer `next` to the following node; the last node's `next` is `nullptr`. The list itself remembers only the **head** (first node).

```
head ──► [ commit 3 | • ]──► [ commit 2 | • ]──► [ commit 1 | null ]
```

**Compared with an array:** inserting at the front is O(1) (no shifting), but there is no `a[i]`: reaching the *i*-th node means walking *i* steps, so searching is O(n).

**Where it is used.** `Repository` keeps one `SinglyLinkedList<Commit>`. Every new commit is pushed at the **head**, so the list is naturally ordered **newest → oldest**, which is exactly the order `log` shows by default.

**Lines 1–2**

```cpp
 1 | // LinkedList.h - singly linked list. MiniGit uses it to store commits,
 2 | // newest at the head (insert at head is O(1)).
```

Header comment (two lines) and the include guard. `<cstddef>` is for `std::size_t`.

**Lines 3–4**

```cpp
 3 | #ifndef LINKEDLIST_H
 4 | #define LINKEDLIST_H
```

Include guard *(see 2.1)*.

**Line 6**

```cpp
 6 | #include <cstddef>
```

Brings in `std::size_t`.

**Lines 8–10**

```cpp
 8 | template <typename T>
 9 | class SinglyLinkedList {
10 | public:
```

A template *(see 2.7)*: the list can hold any type `T`; MiniGit uses `SinglyLinkedList<Commit>`. Then the class begins and `public:` starts the interface.

**Lines 11–15**

```cpp
11 |     struct Node {
12 |         T value;
13 |         Node* next;
14 |         Node(const T& v, Node* n) : value(v), next(n) {}
15 |     };
```

The **node**, defined *inside* the list class (a *nested type*), so outside code writes `SinglyLinkedList<Commit>::Node`.

* `T value;` – the stored item (here a whole `Commit`, copied into the node).
* `Node* next;` – pointer to the next node, `nullptr` at the end.
* The constructor takes a value and the next pointer and fills both members through the initialiser list.

It is a `struct`, so its members are public by default, because the list and `Repository` need to walk through nodes.

**Line 17**

```cpp
17 |     SinglyLinkedList() : head_(nullptr), size_(0) {}
```

**Constructor:** an empty list has `head_ == nullptr` and `size_ == 0`.

**Lines 18–19**

```cpp
18 |     SinglyLinkedList(const SinglyLinkedList&) = delete;
19 |     SinglyLinkedList& operator=(const SinglyLinkedList&) = delete;
```

**Copying is forbidden** *(see 2.5)*. If the list were copied, two lists would own the same nodes and both destructors would free them. `= delete` turns that mistake into a *compile-time error*. Lines 18-19 delete the copy constructor and the copy assignment.

**Line 20**

```cpp
20 |     ~SinglyLinkedList() { clear(); }
```

**Destructor** — frees every node by calling `clear()`, so no memory is leaked when the repository object ends.

**Lines 22–27**

```cpp
22 |     // O(1). Returns a pointer to the stored value; it stays valid until clear().
23 |     T* pushFront(const T& value) {
24 |         head_ = new Node(value, head_);
25 |         ++size_;
26 |         return &head_->value;
27 |     }
```

**`pushFront` — insert at the head. O(1).**

* Line 24, read right to left: `new Node(value, head_)` creates a node whose `next` is the *old head*; the result becomes the *new head*. Two pointer changes — no matter how long the list is.
* Line 25: count the new node.
* Line 26: return the address of the value *inside* the node (`&head_->value`). Nodes never move in memory, so this pointer stays valid while the list exists. `Repository` stores this pointer in the hash table so the table and the list share **one** `Commit` object instead of two copies.

**Lines 29–35**

```cpp
29 |     // O(n) linear search by traversal.
30 |     template <typename Pred>
31 |     T* findIf(Pred pred) const {
32 |         for (Node* cur = head_; cur != nullptr; cur = cur->next)
33 |             if (pred(cur->value)) return &cur->value;
34 |         return nullptr;
35 |     }
```

**`findIf` — search by walking the list. O(n).**

It is itself a template (`Pred` = any callable). It starts at the head and follows `next` until `cur` becomes `nullptr`; for each node it calls `pred(value)`; the first node for which the predicate says `true` wins and a pointer to its value is returned. If nothing matches, it returns `nullptr`. This is the "searching by traversal" the proposal requires, and the slow alternative that the hash table beats.

**Lines 37–38**

```cpp
37 |     Node* head() const { return head_; }
38 |     std::size_t size() const { return size_; }
```

Accessors: `head()` lets `Repository` start its own walk (used by `log` and `debug list`); `size()` returns the stored count so we never need to count nodes.

**Lines 40–47**

```cpp
40 |     void clear() {
41 |         while (head_ != nullptr) {
42 |             Node* next = head_->next;
43 |             delete head_;
44 |             head_ = next;
45 |         }
46 |         size_ = 0;
47 |     }
```

**Free every node.** The important detail: save `next` **before** deleting the node (line 42), otherwise after `delete head_` we would read freed memory. Loop until no nodes remain, then reset the size.

**Lines 49–52**

```cpp
49 | private:
50 |     Node* head_;
51 |     std::size_t size_;
52 | };
```

The list's private state: a pointer to the first node and the node count.

**Line 54**

```cpp
54 | #endif
```

End of the include guard.

### Summary of `SinglyLinkedList`

| Operation | Cost |
|---|---|
| `pushFront` | **O(1)** |
| `findIf` (search/traversal) | O(n) |
| walk all nodes | O(n) |
| `clear` / destructor | O(n) |

**Likely viva questions**

* *Why insert at the head and not the tail?* With only a head pointer, adding at the tail needs a walk (O(n)); at the head it is O(1).
* *Is the history ever re-ordered?* No. `log` copies pointers into a temporary array and sorts *that*.
* *What happens if you forget to save `next` before `delete`?* Use-after-free.


---

## 3.3 HashTable.h — hash table with separate chaining (commit lookup)

*File: `src/HashTable.h` — 104 lines*

**Concept.** A hash table finds a value from a **key** in about one step. It keeps an array of **buckets**. A **hash function** turns the key (here a commit-ID string like `"42"`) into a big number; `number % capacity` gives the bucket index.

```
key "2" → hash → 177675 → % 8 → bucket 3
buckets:  [0] null
          [1] null
          [2] null
          [3] ("2",→commit2) ──► ("10",→commit10) ──► null     ← a CHAIN
          ...
```

Two keys can land in the same bucket (a **collision**). With **separate chaining** each bucket holds a small linked list of entries, so colliding keys simply sit in the same chain.

**Speed.** If the hash spreads keys evenly and the table is not too full, chains are short: lookup/insert are **O(1) average**. If everything collides, one chain has all n entries: **O(n) worst case**. The **load factor** = entries ÷ buckets controls chain length; we keep it ≤ 0.75 by doubling the number of buckets (*rehashing*).

**Where it is used.** `HashTable<Commit*>`: key = commit ID string, value = pointer to the commit in the linked list. `find`, `restore` and `diff` use it to get a commit directly.

**Lines 1–2**

```cpp
  1 | // HashTable.h - hash table with separate chaining, string keys.
  2 | // MiniGit uses it to map a commit ID to its commit record.
```

Header comment and include guard.

**Lines 3–4**

```cpp
  3 | #ifndef HASHTABLE_H
  4 | #define HASHTABLE_H
```

Include guard *(see 2.1)*.

**Lines 6–9**

```cpp
  6 | #include <cstddef>
  7 | #include <string>
  8 | 
  9 | #include "DynArray.h"
```

`std::size_t`, `std::string` for keys, and `DynArray` (used only by the debug helper `keysInBucket`).

**Lines 11–13**

```cpp
 11 | template <typename V>
 12 | class HashTable {
 13 | public:
```

Template on the **value** type `V` only; keys are always `std::string`. MiniGit uses `V = Commit*`. `public:` begins the interface.

**Lines 14–18**

```cpp
 14 |     explicit HashTable(std::size_t initialCapacity = 8)
 15 |         : buckets_(nullptr), cap_(initialCapacity < 2 ? 2 : initialCapacity),
 16 |           size_(0), lastSteps_(0) {
 17 |         buckets_ = new Entry*[cap_]();  // () zero-initialises every bucket to nullptr
 18 |     }
```

**Constructor.** `initialCapacity` defaults to 8 buckets.

* `explicit` stops accidental conversions such as `HashTable<int> t = 5;`.
* `cap_` is the requested size, but never less than 2 (`cond ? 2 : initialCapacity`) so the modulo is always valid.
* Line 17 allocates the bucket array: `new Entry*[cap_]()` creates `cap_` **pointers to Entry**. The empty parentheses `()` make C++ set every pointer to `nullptr` (all buckets empty). Without them the pointers would contain garbage.

**Lines 19–20**

```cpp
 19 |     HashTable(const HashTable&) = delete;
 20 |     HashTable& operator=(const HashTable&) = delete;
```

Copying forbidden, as for the list *(see 2.5)*: two tables would share the same chains.

**Lines 21–24**

```cpp
 21 |     ~HashTable() {
 22 |         for (std::size_t i = 0; i < cap_; ++i) freeChain(buckets_[i]);
 23 |         delete[] buckets_;
 24 |     }
```

**Destructor.** For every bucket, free its chain with `freeChain`, then free the bucket array itself with `delete[]`.

**Lines 26–35**

```cpp
 26 |     // Insert a new key, or overwrite the value if the key exists. Average O(1).
 27 |     void insert(const std::string& key, const V& value) {
 28 |         std::size_t idx = hashKey(key) % cap_;
 29 |         for (Entry* e = buckets_[idx]; e != nullptr; e = e->next) {
 30 |             if (e->key == key) { e->value = value; return; }
 31 |         }
 32 |         buckets_[idx] = new Entry{key, value, buckets_[idx]};  // new head of the chain
 33 |         ++size_;
 34 |         if (size_ * 4 > cap_ * 3) rehash(cap_ * 2);  // keep load factor <= 0.75
 35 |     }
```

**`insert` — average O(1).**

1. Line 28: compute the bucket: `hashKey(key) % cap_`.
2. Lines 29-31: walk that chain. If an entry with the **same key** exists, overwrite its value and return — keys are unique.
3. Line 32: otherwise create a new `Entry{key, value, buckets_[idx]}` whose `next` is the old first entry, and make it the new head of the chain (the same trick as `pushFront`). `Entry{...}` uses *brace initialisation* to fill the three members in order.
4. Line 33: count it.
5. Line 34: `size_ * 4 > cap_ * 3` is the load-factor test `size/cap > 0.75` written with integers (no decimals, no rounding trouble). If true, call `rehash(cap_ * 2)`.

**Lines 37–46**

```cpp
 37 |     // Average O(1). Returns nullptr when the key is absent.
 38 |     V* find(const std::string& key) {
 39 |         std::size_t idx = hashKey(key) % cap_;
 40 |         lastSteps_ = 0;
 41 |         for (Entry* e = buckets_[idx]; e != nullptr; e = e->next) {
 42 |             ++lastSteps_;
 43 |             if (e->key == key) return &e->value;
 44 |         }
 45 |         return nullptr;
 46 |     }
```

**`find` — average O(1).**

* Same bucket calculation. Before walking, `lastSteps_` is reset to 0; each chain node visited increments it. So after a `find`, `lastSteps()` tells *how many entries were examined* — the `find` command prints this to prove that lookup is not scanning the whole history.
* If the key matches, return a **pointer to the stored value** (`&e->value`) so the caller can read or modify it.
* If the chain ends without a match, return `nullptr` ("not found"). The caller must check for this.

**Lines 48–50**

```cpp
 48 |     std::size_t size() const { return size_; }
 49 |     std::size_t capacity() const { return cap_; }
 50 |     std::size_t lastSteps() const { return lastSteps_; }  // chain nodes examined by last find()
```

Small read-only getters: number of entries, number of buckets, and the chain-steps counter of the latest `find`.

**Lines 52–56**

```cpp
 52 |     // Used by the "debug hash" command to show the bucket layout.
 53 |     void keysInBucket(std::size_t i, DynArray<std::string>& out) const {
 54 |         out.clear();
 55 |         for (Entry* e = buckets_[i]; e != nullptr; e = e->next) out.push_back(e->key);
 56 |     }
```

**`keysInBucket`** copies the keys of one bucket's chain into a `DynArray`. Only the `debug hash` command uses it, to print the table so you can *show* the bucket layout during the demo. `out` is an output parameter *(see 2.6)*.

**Line 58**

```cpp
 58 | private:
```

Private section starts. Members declared here are hidden from other code.

**Lines 59–63**

```cpp
 59 |     struct Entry {
 60 |         std::string key;
 61 |         V value;
 62 |         Entry* next;
 63 |     };
```

One **chain node**: the key, the stored value, and a pointer to the next entry in the same bucket. It is private because nobody outside needs it.

**Lines 65–70**

```cpp
 65 |     // djb2 string hash: h = h * 33 + c
 66 |     static std::size_t hashKey(const std::string& s) {
 67 |         std::size_t h = 5381;
 68 |         for (char c : s) h = ((h << 5) + h) + static_cast<unsigned char>(c);
 69 |         return h;
 70 |     }
```

**The hash function (djb2).** Start from the magic number 5381 and, for each character, compute `h = h*33 + c`.

* `(h << 5) + h` is `h*32 + h = h*33` using a bit shift (a classic speed trick).
* `static_cast<unsigned char>(c)` makes sure the character is read as 0..255 and never negative.
* `size_t` arithmetic simply wraps around on overflow, which is fine for hashing.
* `static` means the function does not use any table data, so it is not tied to an object.

Result: similar strings (`"1"`, `"2"`, `"10"`) still scatter across buckets.

**Lines 72–78**

```cpp
 72 |     static void freeChain(Entry* e) {
 73 |         while (e != nullptr) {
 74 |             Entry* next = e->next;
 75 |             delete e;
 76 |             e = next;
 77 |         }
 78 |     }
```

Frees one chain: remember the next entry, delete the current one, move on (the same safe pattern as the linked list's `clear`).

**Lines 80–96**

```cpp
 80 |     // Move every existing entry into a bigger bucket array. O(n).
 81 |     void rehash(std::size_t newCap) {
 82 |         Entry** fresh = new Entry*[newCap]();
 83 |         for (std::size_t i = 0; i < cap_; ++i) {
 84 |             Entry* e = buckets_[i];
 85 |             while (e != nullptr) {
 86 |                 Entry* next = e->next;
 87 |                 std::size_t idx = hashKey(e->key) % newCap;
 88 |                 e->next = fresh[idx];
 89 |                 fresh[idx] = e;
 90 |                 e = next;
 91 |             }
 92 |         }
 93 |         delete[] buckets_;
 94 |         buckets_ = fresh;
 95 |         cap_ = newCap;
 96 |     }
```

**`rehash` — grow the table. O(n).**

Why needed? A bucket index is `hash % cap_`. When `cap_` changes, every entry's index changes, so entries must be redistributed.

1. Line 82: allocate a bigger bucket array (all `nullptr`).
2. Walk every old bucket and every entry in it. For each entry, remember `next`, compute its **new** index, and *relink the same entry object* at the head of the new chain (no new allocation, no copying).
3. Free the old bucket array, then adopt the new array and capacity.

Because we double each time, rehashing happens rarely, so `insert` stays O(1) amortised.

**Lines 98–102**

```cpp
 98 |     Entry** buckets_;
 99 |     std::size_t cap_;
100 |     std::size_t size_;
101 |     std::size_t lastSteps_;
102 | };
```

Data members: the bucket array (an array of `Entry*`, hence `Entry**`), the number of buckets, the number of stored entries, and the debugging counter of the last `find`.

**Line 104**

```cpp
104 | #endif
```

End of the include guard.

### Summary of `HashTable`

| Operation | Average | Worst case |
|---|---|---|
| `insert` | O(1) | O(n) |
| `find` | O(1) | O(n) |
| `rehash` | O(n) (rare) | O(n) |

**Likely viva questions**

* *What is a collision, and how do you handle it?* Two keys in one bucket; we chain entries in a linked list inside the bucket.
* *Why keep the load factor ≤ 0.75?* To keep chains short, so lookups stay near O(1).
* *Why O(n) in the worst case?* If every key lands in one bucket the table degenerates into a linked list.
* *Why must `rehash` recompute every entry's bucket?* The index is `hash % capacity`; when the capacity changes, every index changes.
* *Why does the table store `Commit*` instead of `Commit`?* To avoid duplicating commit data; the list owns the commit, the table only points to it.


---

## 3.4 Stack.h — linked stack (rollback states)

*File: `src/Stack.h` — 60 lines*

**Concept.** A **stack** is *last-in, first-out* (LIFO), like a pile of plates: you can only add (`push`) or remove (`pop`) at the **top**.

```
push(A) push(B) push(C)          pop() → C      pop() → B
 top → [C]                        top → [B]      top → [A]
       [B]                              [A]
       [A]
```

Our stack is built from linked nodes (new nodes are inserted at the head, which is the top), so every operation is O(1) and there is no capacity limit.

**Where it is used.** Each `restore` first *pushes* the current state of the tracked files. `rollback` *pops* the top state and writes it back. Last restore undone first = exactly the stack rule.

**Lines 1–2**

```cpp
 1 | // Stack.h - LIFO stack built from linked nodes.
 2 | // MiniGit uses it to remember working-file states for "rollback".
```

Header comment and include guard.

**Lines 3–4**

```cpp
 3 | #ifndef STACK_H
 4 | #define STACK_H
```

Include guard *(see 2.1)*.

**Line 6**

```cpp
 6 | #include <cstddef>
```

For `std::size_t`.

**Lines 8–10**

```cpp
 8 | template <typename T>
 9 | class Stack {
10 | public:
```

Template: the stack can hold any `T`. MiniGit uses `Stack<WorkState>`. `public:` starts the interface.

**Line 11**

```cpp
11 |     Stack() : top_(nullptr), size_(0) {}
```

Empty stack: `top_` is `nullptr` and the size is 0.

**Lines 12–13**

```cpp
12 |     Stack(const Stack&) = delete;
13 |     Stack& operator=(const Stack&) = delete;
```

Copying is forbidden *(see 2.5)* — two stacks would share nodes. Lines 12-13 delete copy construction and assignment.

**Line 14**

```cpp
14 |     ~Stack() { clear(); }
```

Destructor frees all nodes by calling `clear()`.

**Lines 16–19**

```cpp
16 |     void push(const T& value) {  // O(1)
17 |         top_ = new Node{value, top_};
18 |         ++size_;
19 |     }
```

**`push` — O(1).** `new Node{value, top_}` builds a node holding a copy of `value` whose `next` is the current top; it becomes the new top. `++size_` updates the count. (Compare with `pushFront` of the list: the stack *is* a list that only works at the head.)

**Lines 21–29**

```cpp
21 |     bool pop(T& out) {  // O(1). Returns false if the stack is empty.
22 |         if (top_ == nullptr) return false;
23 |         Node* old = top_;
24 |         out = old->value;
25 |         top_ = old->next;
26 |         delete old;
27 |         --size_;
28 |         return true;
29 |     }
```

**`pop` — O(1).** It returns `true` on success and `false` if there was nothing to pop.

1. Empty check (`top_ == nullptr`): return `false`; `out` is untouched.
2. Remember the old top, copy its value into the caller's `out` (an output parameter *(see 2.6)*).
3. Move `top_` down to the next node, free the old node, decrement the size, return `true`.

We return the value through a parameter instead of as a return value so that "empty" can be reported separately from a valid value.

**Line 31**

```cpp
31 |     const T* peek() const { return top_ ? &top_->value : nullptr; }  // O(1)
```

**`peek` — O(1).** Look at the top item without removing it. It returns a pointer to it, or `nullptr` when the stack is empty (`cond ? a : b`). Returning a `const` pointer means the caller can read but not modify the item.

**Lines 33–41**

```cpp
33 |     // depthFromTop 0 = top element. O(depth); used only by the debug command.
34 |     const T* at(std::size_t depthFromTop) const {
35 |         Node* cur = top_;
36 |         while (cur != nullptr && depthFromTop > 0) {
37 |             cur = cur->next;
38 |             --depthFromTop;
39 |         }
40 |         return cur ? &cur->value : nullptr;
41 |     }
```

**`at(depth)` — O(depth).** Looks `depth` steps below the top (0 = the top). A real stack does not allow this, so it is documented as *debug only*: the `debug stack` command uses it to print every saved state without destroying the stack.

**Lines 43–44**

```cpp
43 |     bool empty() const { return top_ == nullptr; }
44 |     std::size_t size() const { return size_; }
```

`empty()` and `size()`: O(1) getters.

**Lines 46–49**

```cpp
46 |     void clear() {
47 |         T discard;
48 |         while (pop(discard)) {}
49 |     }
```

**Remove everything.** `T discard;` is a throw-away variable; `while (pop(discard)) {}` pops until `pop` returns `false`. The loop body is empty because the work happens in the condition. Reusing `pop` guarantees nodes are freed the same correct way.

**Lines 51–58**

```cpp
51 | private:
52 |     struct Node {
53 |         T value;
54 |         Node* next;
55 |     };
56 |     Node* top_;
57 |     std::size_t size_;
58 | };
```

Private section: a nested `Node` (value + pointer to the node below it), the pointer to the top, and the item count.

**Line 60**

```cpp
60 | #endif
```

End of the include guard.

### Summary of `Stack`

| Operation | Cost |
|---|---|
| `push`, `pop`, `peek`, `empty`, `size` | **O(1)** |
| `clear` | O(n) |

(As the proposal says, O(1) *excluding the cost of copying* the stored value: pushing a `WorkState` copies all the file texts inside it.)

**Likely viva questions**

* *Why a stack and not a queue?* Undo must reverse the **latest** action first.
* *Array-based or linked?* We used linked nodes: no capacity limit and no resizing.
* *How does the stack survive between program runs?* `Repository` mirrors it in `.minigit/rollback/1`, `2`, … and `loadRollbackStack()` rebuilds it (folder 1 at the bottom, highest number on top).


---

## 3.5 MergeSort.h — stable merge sort (sorted history display)

*File: `src/MergeSort.h` — 35 lines*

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

**Line 1**

```cpp
 1 | // MergeSort.h - stable top-down merge sort for DynArray.
```

File comment.

**Lines 2–3**

```cpp
 2 | #ifndef MERGESORT_H
 3 | #define MERGESORT_H
```

Include guard *(see 2.1)*.

**Lines 5–7**

```cpp
 5 | #include <cstddef>
 6 | 
 7 | #include "DynArray.h"
```

`std::size_t`, and our own `DynArray`, because the sort works on `DynArray<T>`.

**Lines 9–11**

```cpp
 9 | // Sorts the half-open range [lo, hi) of a. tmp is scratch space of the same size.
10 | template <typename T, typename Less>
11 | void mergeSortRange(DynArray<T>& a, DynArray<T>& tmp, std::size_t lo, std::size_t hi, Less less) {
```

**Signature of the recursive worker.**

* `template <typename T, typename Less>` – two blanks to fill: the element type and the comparator type. The compiler deduces both from the call, so callers never write them.
* `a` – the array being sorted, passed **by reference** (`&`) so changes are visible to the caller.
* `tmp` – scratch space as long as `a`, created once by the caller so we do not allocate in every recursive call.
* `[lo, hi)` is a **half-open range**: it includes index `lo` but *excludes* `hi`. Its length is simply `hi - lo`, and adjacent halves `[lo,mid)` and `[mid,hi)` never overlap.

**Line 12**

```cpp
12 |     if (hi - lo < 2) return;  // 0 or 1 element: already sorted
```

**Base case.** A range with 0 or 1 item is already sorted, so stop. Without this line the recursion would never end.

**Lines 13–15**

```cpp
13 |     std::size_t mid = lo + (hi - lo) / 2;
14 |     mergeSortRange(a, tmp, lo, mid, less);   // sort left half
15 |     mergeSortRange(a, tmp, mid, hi, less);   // sort right half
```

**Divide.** `mid` is the split point; `lo + (hi - lo) / 2` is the safe way to compute the middle (it cannot overflow). The two recursive calls sort `[lo, mid)` and `[mid, hi)`. When both calls return, each half is sorted.

**Lines 17–21**

```cpp
17 |     std::size_t i = lo, j = mid, k = lo;     // merge the two sorted halves
18 |     while (i < mid && j < hi) {
19 |         if (less(a[j], a[i])) tmp[k++] = a[j++];  // take right only if strictly smaller
20 |         else                  tmp[k++] = a[i++];  // ties go left => stable
21 |     }
```

**Merge, step 1: set up three indexes.** `i` walks the left half, `j` the right half, `k` is the next free place in `tmp`.

**Merge loop:** while *both* halves still have items, compare their current front items. If the right one is **strictly smaller** (`less(a[j], a[i])`), copy it to `tmp` and advance `j`; otherwise copy the left one and advance `i`. `tmp[k++] = a[j++]` means "copy, then move both counters on".

*Stability:* for equal items `less(a[j], a[i])` is false, so the **left** (earlier) item is taken first, and equal items keep their original order.

**Lines 22–25**

```cpp
22 |     while (i < mid) tmp[k++] = a[i++];
23 |     while (j < hi)  tmp[k++] = a[j++];
24 |     for (k = lo; k < hi; ++k) a[k] = tmp[k];
25 | }
```

**Merge, step 2: leftovers.** When one half runs out, the rest of the other half is already sorted and larger than everything copied so far, so copy it as it is. Only one of these two loops actually has work to do.

**Merge, step 3:** copy `tmp[lo..hi)` back into `a[lo..hi)`, so the range is now sorted in place.

**Lines 27–33**

```cpp
27 | // O(n log n) time, O(n) extra space. less(x, y) means "x must come before y".
28 | template <typename T, typename Less>
29 | void mergeSort(DynArray<T>& a, Less less) {
30 |     DynArray<T> tmp;
31 |     tmp.assign(a.size(), T());
32 |     mergeSortRange(a, tmp, 0, a.size(), less);
33 | }
```

**The public function.** The caller just writes `mergeSort(array, comparator)`.

1. Create the scratch array `tmp`.
2. Fill it with `a.size()` default values (`T()` makes an empty `T`: `0` for numbers, `""` for strings, `nullptr` for pointers) so that `tmp[k]` is valid for every `k`.
3. Start the recursion on the whole range `[0, size)`.

**Line 35**

```cpp
35 | #endif
```

End of include guard.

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


---

## 3.6 LCS.h — Longest Common Subsequence diff (dynamic programming)

*File: `src/LCS.h` — 69 lines*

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

**Line 1**

```cpp
 1 | // LCS.h - line-by-line diff using the Longest Common Subsequence (dynamic programming).
```

File comment.

**Lines 2–3**

```cpp
 2 | #ifndef LCS_H
 3 | #define LCS_H
```

Include guard *(see 2.1)*.

**Lines 5–8**

```cpp
 5 | #include <cstddef>
 6 | #include <string>
 7 | 
 8 | #include "DynArray.h"
```

`std::size_t`, `std::string` for lines, and our `DynArray`.

**Line 10**

```cpp
10 | enum class DiffOp { Common, Removed, Added };
```

`DiffOp` says what happened to a line: `Common` (unchanged), `Removed` (only in the old file) or `Added` (only in the new file). An `enum class` *(see 2.11)* is type-safe: you must write `DiffOp::Added`.

**Lines 12–15**

```cpp
12 | struct DiffLine {
13 |     DiffOp op;
14 |     std::string text;
15 | };
```

One line of the result: what happened to it (`op`) plus its text.

**Lines 17–22**

```cpp
17 | struct DiffResult {
18 |     DynArray<DiffLine> lines;  // full edit script, in file order
19 |     std::size_t lcsLength = 0;
20 |     std::size_t added = 0;
21 |     std::size_t removed = 0;
22 | };
```

The complete answer:

* `lines` – the full edit script in file order (unchanged, removed and added lines);
* `lcsLength` – how many lines were unchanged;
* `added`, `removed` – counters used for the summary line. `= 0` gives them default starting values.

**Lines 24–26**

```cpp
24 | // a = old version, b = new version. O(n*m) time and space.
25 | inline DiffResult diffLines(const DynArray<std::string>& a, const DynArray<std::string>& b) {
26 |     const std::size_t n = a.size(), m = b.size(), cols = m + 1;
```

**The function.** `inline` lets the definition sit in a header without causing "defined twice" link errors. Parameters are `const` references *(see 2.6)*: we only read the two files and avoid copying them.

`n` and `m` are the numbers of old and new lines. `cols = m + 1` is the table width (one extra column for the empty prefix).

**Lines 28–30**

```cpp
28 |     // t[i*cols + j] = LCS length of the first i lines of a and the first j lines of b.
29 |     DynArray<std::size_t> t;
30 |     t.assign((n + 1) * cols, 0);
```

**Create the table.** We use a *flat* one-dimensional `DynArray` of size (n+1)×(m+1) instead of an array of arrays. The cell for (row `i`, column `j`) sits at index `i*cols + j`. `assign(..., 0)` fills everything with 0, which also gives row 0 and column 0 their required zeros.

**Lines 31–40**

```cpp
31 |     for (std::size_t i = 1; i <= n; ++i) {
32 |         for (std::size_t j = 1; j <= m; ++j) {
33 |             if (a[i - 1] == b[j - 1]) {
34 |                 t[i * cols + j] = t[(i - 1) * cols + (j - 1)] + 1;
35 |             } else {
36 |                 std::size_t up = t[(i - 1) * cols + j], left = t[i * cols + (j - 1)];
37 |                 t[i * cols + j] = up > left ? up : left;
38 |             }
39 |         }
40 |     }
```

**Fill the table** row by row, from top-left to bottom-right, so that the three neighbouring cells we need are already computed.

* Lines are compared with `a[i-1] == b[j-1]`: row `i` of the table refers to the *i*-th line, which has index `i-1` in the array (the table is one bigger than the files).
* **Match:** take the diagonal cell `(i-1, j-1)` and add 1.
* **No match:** take the larger of the cell above (`up`, skip an old line) and the cell to the left (`left`, skip a new line). The `?:` writes `max` by hand.

Two nested loops over n and m rows/columns → **O(n·m)**.

**Lines 42–56**

```cpp
42 |     // Walk back from the bottom-right corner, producing the script in reverse.
43 |     DynArray<DiffLine> rev;
44 |     std::size_t i = n, j = m;
45 |     while (i > 0 || j > 0) {
46 |         if (i > 0 && j > 0 && a[i - 1] == b[j - 1]) {
47 |             rev.push_back(DiffLine{DiffOp::Common, a[i - 1]});
48 |             --i; --j;
49 |         } else if (j > 0 && (i == 0 || t[i * cols + (j - 1)] >= t[(i - 1) * cols + j])) {
50 |             rev.push_back(DiffLine{DiffOp::Added, b[j - 1]});
51 |             --j;
52 |         } else {
53 |             rev.push_back(DiffLine{DiffOp::Removed, a[i - 1]});
54 |             --i;
55 |         }
56 |     }
```

**Backtracking.** `i` and `j` start at the bottom-right corner `(n, m)`. We loop until we reach the top-left corner (both zero). Each iteration decides what happened to **one** line:

1. **Both current lines equal** → it is unchanged: record `Common`, move diagonally (`--i; --j`).
2. **Else if we can move left** (`j > 0`) *and* either the old file is used up (`i == 0`) or the left cell is at least as good as the cell above → the new line `b[j-1]` is **Added**; move left (`--j`).
3. **Otherwise** the old line `a[i-1]` is **Removed**; move up (`--i`).

When values tie we prefer "Added" while going backwards, which after reversing prints removed lines **before** added lines — the same style as real diff tools. We build the script in a temporary array `rev` because backtracking discovers it from the *end* of the files to the beginning. The loop makes at most n+m steps: O(n+m).

**Lines 58–67**

```cpp
58 |     DiffResult result;
59 |     result.lcsLength = t[n * cols + m];
60 |     for (std::size_t k = rev.size(); k > 0; --k) {  // reverse into file order
61 |         const DiffLine& line = rev[k - 1];
62 |         if (line.op == DiffOp::Added) ++result.added;
63 |         if (line.op == DiffOp::Removed) ++result.removed;
64 |         result.lines.push_back(line);
65 |     }
66 |     return result;
67 | }
```

**Build the final answer.**

* `lcsLength` is the bottom-right cell of the table.
* The `for` loop copies `rev` into `result.lines` **backwards** (`k` goes from `rev.size()` down to 1 and we read `rev[k-1]`), which puts the lines in normal file order. While copying, it counts the added and removed lines.
* The function returns `result` (moved out cheaply, *see* the move constructor in 3.1).

**Line 69**

```cpp
69 | #endif
```

End of include guard.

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


---

## 3.7 FileUtils.h — the file-storage layer (declarations)

*File: `src/FileUtils.h` — 32 lines*

Everything that touches the hard disk goes through the small set of functions declared here. This keeps `Repository` readable: it says *what* to do (`fu::copyFileOverwrite(a, b)`) and not *how*. A **declaration** only states the name, parameters and return type; the **definition** (the body) lives in `FileUtils.cpp`.

**Line 1**

```cpp
 1 | // FileUtils.h - small helpers for reading/writing files and folders.
```

File comment.

**Lines 2–3**

```cpp
 2 | #ifndef FILEUTILS_H
 3 | #define FILEUTILS_H
```

Include guard *(see 2.1)*.

**Lines 5–7**

```cpp
 5 | #include <string>
 6 | 
 7 | #include "DynArray.h"
```

We need `std::string` and our `DynArray` in the declarations.

**Line 9**

```cpp
 9 | namespace fu {
```

Everything is placed in the **namespace** `fu` *(see 2.2)*, so callers write `fu::readFile(...)`. It cannot clash with names in other code.

**Lines 11–14**

```cpp
11 | bool exists(const std::string& path);
12 | bool isDirectory(const std::string& path);
13 | bool makeDirs(const std::string& path);
14 | bool removeAll(const std::string& path);
```

Path tests and folder operations. All return `bool` (`true` = success), and none throw exceptions.

* `exists` – is there a file or folder at this path?
* `isDirectory` – is it a folder?
* `makeDirs` – create the folder *and any missing parent folders* (like `mkdir -p`).
* `removeAll` – delete a file, or a folder with everything in it.

**Lines 16–18**

```cpp
16 | bool readFile(const std::string& path, std::string& out);
17 | bool writeFile(const std::string& path, const std::string& content);
18 | bool copyFileOverwrite(const std::string& from, const std::string& to);
```

File content operations:

* `readFile(path, out)` – put the **whole file** into the string `out` (an output parameter *(see 2.6)*); returns `false` if the file cannot be opened.
* `writeFile(path, content)` – create/overwrite a file with `content`.
* `copyFileOverwrite(from, to)` – copy one file onto another.

**Lines 20–21**

```cpp
20 | // Names (not paths) of the regular files directly inside dir, sorted A-Z.
21 | DynArray<std::string> listFiles(const std::string& dir);
```

`listFiles(dir)` – returns the **names** of the regular files directly inside a folder, sorted A→Z. Sub-folders are ignored.

**Lines 23–25**

```cpp
23 | DynArray<std::string> splitLines(const std::string& text);
24 | bool looksBinary(const std::string& content);
25 | bool isSafeFilename(const std::string& name);
```

Text helpers:

* `splitLines` – cut a file's text into a list of lines (needed by the LCS diff).
* `looksBinary` – is this probably not a text file? (contains a zero byte).
* `isSafeFilename` – does the name stay inside the project folder? (blocks `../x`, hidden files, names containing `/`).

**Lines 27–28**

```cpp
27 | std::string joinPath(const std::string& a, const std::string& b);
28 | std::string formatTime(long long timestamp);
```

`joinPath("a", "b")` → `"a/b"`; `formatTime` turns a Unix timestamp into a readable local date such as `2026-11-23 09:45:34`.

**Line 30**

```cpp
30 | }  // namespace fu
```

Closes the namespace.

**Line 32**

```cpp
32 | #endif
```

Ends the include guard.


---

## 3.8 FileUtils.cpp — file-storage layer (definitions)

*File: `src/FileUtils.cpp` — 115 lines*

This file implements the functions declared above using the C++ standard library: `<fstream>` for reading and writing file contents, and `<filesystem>` for folders *(see 2.10)*. Most filesystem functions are called with an `std::error_code ec` argument. If something fails (missing folder, no permission) the code is stored in `ec` instead of throwing an exception, and we turn it into a simple `true/false`.

**Line 1**

```cpp
  1 | // FileUtils.cpp - implementation of the file helpers.
```

File comment.

**Lines 2–9**

```cpp
  2 | #include "FileUtils.h"
  3 | 
  4 | #include <ctime>
  5 | #include <filesystem>
  6 | #include <fstream>
  7 | #include <sstream>
  8 | 
  9 | #include "MergeSort.h"
```

First include our own header (this checks that the declarations and definitions match), then the library headers: `<ctime>` for time functions, `<filesystem>` for folders, `<fstream>` for file streams, `<sstream>` for string streams. Finally `MergeSort.h`, because `listFiles` sorts the names.

**Line 11**

```cpp
 11 | namespace fs = std::filesystem;
```

A short alias: from now on `fs::exists` means `std::filesystem::exists`.

**Line 13**

```cpp
 13 | namespace fu {
```

Open our namespace so the definitions below match the declarations.

**Lines 15–18**

```cpp
 15 | bool exists(const std::string& path) {
 16 |     std::error_code ec;
 17 |     return fs::exists(path, ec);
 18 | }
```

**`exists`.** Declares an error code `ec` and asks the filesystem. The `ec` overload never throws; for a path that does not exist it just returns `false`.

**Lines 20–23**

```cpp
 20 | bool isDirectory(const std::string& path) {
 21 |     std::error_code ec;
 22 |     return fs::is_directory(path, ec);
 23 | }
```

**`isDirectory`** — the same pattern with `fs::is_directory`. `Repository::isRepo()` uses it to see whether `.minigit` exists.

**Lines 25–29**

```cpp
 25 | bool makeDirs(const std::string& path) {
 26 |     std::error_code ec;
 27 |     fs::create_directories(path, ec);
 28 |     return !ec;
 29 | }
```

**`makeDirs`.** `create_directories` makes every missing folder in the path. `!ec` is `true` when no error occurred; an error code converts to `true` when it holds an error, so `!ec` means success.

**Lines 31–35**

```cpp
 31 | bool removeAll(const std::string& path) {
 32 |     std::error_code ec;
 33 |     fs::remove_all(path, ec);
 34 |     return !ec;
 35 | }
```

**`removeAll`.** Deletes a file or a whole folder tree. Used to clear the staging area and remove a rollback state.

**Lines 37–44**

```cpp
 37 | bool readFile(const std::string& path, std::string& out) {
 38 |     std::ifstream in(path, std::ios::binary);
 39 |     if (!in) return false;
 40 |     std::ostringstream buffer;
 41 |     buffer << in.rdbuf();
 42 |     out = buffer.str();
 43 |     return true;
 44 | }
```

**`readFile`** — read a whole file into a string.

1. Open an input stream. `std::ios::binary` reads the bytes exactly as they are (no newline translation).
2. `if (!in) return false;` — a stream converts to `false` when it failed to open.
3. Create an `ostringstream` (a stream that writes into a string).
4. `buffer << in.rdbuf();` pours the entire file buffer into it in one operation — simple and fast.
5. Put the collected text into the caller's `out` and return `true`.

**Lines 46–51**

```cpp
 46 | bool writeFile(const std::string& path, const std::string& content) {
 47 |     std::ofstream out(path, std::ios::binary | std::ios::trunc);
 48 |     if (!out) return false;
 49 |     out << content;
 50 |     return static_cast<bool>(out);
 51 | }
```

**`writeFile`** — write a string to a file.

`std::ios::trunc` empties the file first if it exists (overwrite). After `out << content;` we return whether the stream is still healthy (`static_cast<bool>(out)` — a disk-full error would make it `false`). The file closes automatically when `out` goes out of scope (RAII *(see 2.4)*).

**Lines 53–56**

```cpp
 53 | bool copyFileOverwrite(const std::string& from, const std::string& to) {
 54 |     std::string content;
 55 |     return readFile(from, content) && writeFile(to, content);
 56 | }
```

**`copyFileOverwrite`.** Read the source then write the target. `&&` is short-circuit: if reading fails, writing is skipped and `false` is returned. We copy by reading/writing (rather than `fs::copy_file`) so that the behaviour is the same on every system.

**Lines 58–66**

```cpp
 58 | DynArray<std::string> listFiles(const std::string& dir) {
 59 |     DynArray<std::string> names;
 60 |     std::error_code ec;
 61 |     for (fs::directory_iterator it(dir, ec), end; !ec && it != end; it.increment(ec)) {
 62 |         if (it->is_regular_file(ec)) names.push_back(it->path().filename().string());
 63 |     }
 64 |     mergeSort(names, [](const std::string& x, const std::string& y) { return x < y; });
 65 |     return names;
 66 | }
```

**`listFiles`** — names of the files in a folder, alphabetically.

* Line `fs::directory_iterator it(dir, ec), end;` creates an iterator at the first entry and a default-constructed `end` marker. The loop continues while there is no error and `it != end`; `it.increment(ec)` moves to the next entry.
* `is_regular_file` filters out sub-folders. `it->path().filename().string()` extracts just the file name (without the folder part).
* The names come out in arbitrary order (it depends on the operating system), so they are sorted with **our own merge sort** and a lambda `x < y` *(see 2.8)*. That makes `status`, `add .` and all metadata deterministic.
* The `DynArray` is returned by value; thanks to the move constructor *(see 3.1)* nothing is copied.

**Lines 68–85**

```cpp
 68 | DynArray<std::string> splitLines(const std::string& text) {
 69 |     DynArray<std::string> lines;
 70 |     std::string current;
 71 |     for (char c : text) {
 72 |         if (c == '\n') {
 73 |             if (!current.empty() && current.back() == '\r') current.pop_back();
 74 |             lines.push_back(current);
 75 |             current.clear();
 76 |         } else {
 77 |             current += c;
 78 |         }
 79 |     }
 80 |     if (!current.empty()) {  // last line without a trailing newline
 81 |         if (current.back() == '\r') current.pop_back();
 82 |         lines.push_back(current);
 83 |     }
 84 |     return lines;
 85 | }
```

**`splitLines`** — cut text into lines, the input format for the diff.

We scan the text character by character, collecting characters in `current`.

* On `'\n'` the line is complete. If it ends with `'\r'` (Windows line ending `\r\n`) we remove it so Windows and Linux files compare equal. The line is stored and `current` restarts. Note that an *empty* line is still stored (`lines.push_back(current)` happens even if `current` is empty) — blank lines are real lines.
* Any other character is appended to `current`.
* After the loop, text left in `current` is a last line that had **no** trailing newline; we store it too. A file that ends with `\n` therefore has no phantom empty last line.

Examples: `"a\nb"` → 2 lines; `"a\n"` → 1 line; `""` → 0 lines.

**Lines 87–91**

```cpp
 87 | bool looksBinary(const std::string& content) {
 88 |     for (char c : content)
 89 |         if (c == '\0') return true;
 90 |     return false;
 91 | }
```

**`looksBinary`.** Text files never contain the byte `0` (`'\0'`); programs, images and archives almost always do. One match → binary. `add` uses this to reject binary files, which are out of scope for the project.

**Lines 93–98**

```cpp
 93 | bool isSafeFilename(const std::string& name) {
 94 |     if (name.empty() || name[0] == '.') return false;
 95 |     for (char c : name)
 96 |         if (c == '/' || c == '\\') return false;
 97 |     return true;
 98 | }
```

**`isSafeFilename`.** MiniGit only handles plain files in the project folder. We reject an empty name, a name starting with `.` (hidden files, `.minigit`, `..`) and any name with `/` or `\\`. This blocks tricks like `add ../../secret` or `diff 1 2 ../x` from reading or writing outside the project.

**Lines 100–104**

```cpp
100 | std::string joinPath(const std::string& a, const std::string& b) {
101 |     if (a.empty()) return b;
102 |     if (a.back() == '/') return a + b;
103 |     return a + "/" + b;
104 | }
```

**`joinPath`.** Glue two path parts with exactly one `/` (and skip the slash if the first part is empty or already ends with one).

**Lines 106–113**

```cpp
106 | std::string formatTime(long long timestamp) {
107 |     std::time_t t = static_cast<std::time_t>(timestamp);
108 |     std::tm* local = std::localtime(&t);
109 |     if (local == nullptr) return "unknown time";
110 |     char buf[64];
111 |     std::strftime(buf, sizeof buf, "%Y-%m-%d %H:%M:%S", local);
112 |     return buf;
113 | }
```

**`formatTime`.** A timestamp is a count of seconds since 1 Jan 1970. `std::localtime` converts it to calendar fields (a `std::tm`) in the computer's local time zone; it returns `nullptr` if that fails, which we report as "unknown time". `strftime` prints the fields with a format string: `%Y-%m-%d %H:%M:%S` → `2026-11-23 09:45:34`. `sizeof buf` tells it the buffer size so it cannot overflow.

**Line 115**

```cpp
115 | }  // namespace fu
```

Closes the namespace.

**Likely viva questions**

* *Why store files as full copies?* Simplicity: restore is a plain copy.
* *Why binary mode when reading text?* To make copies byte-exact.
* *Why do you reject names with `/`?* So a user cannot make MiniGit read or overwrite files outside the repository folder.


---

## 3.9 Repository.h — the core logic layer (class declaration)

*File: `src/Repository.h` — 68 lines*

`Repository` is the **brain** of the program. It owns the data structures (list, hash table, stack) and offers **one public method per command**. `main.cpp` only parses the words typed by the user and calls one of these methods. Every command method returns an `int`: **0 for success, 1 for an error**; this becomes the program's *exit code* (shell scripts can test it).

Read this header first: it is the table of contents of `Repository.cpp`.

**Line 1**

```cpp
 1 | // Repository.h - the core logic layer: one public method per CLI command.
```

File comment.

**Lines 2–3**

```cpp
 2 | #ifndef REPOSITORY_H
 3 | #define REPOSITORY_H
```

Include guard *(see 2.1)*.

**Lines 5–10**

```cpp
 5 | #include <string>
 6 | 
 7 | #include "DynArray.h"
 8 | #include "HashTable.h"
 9 | #include "LinkedList.h"
10 | #include "Stack.h"
```

Includes everything the declaration needs: `std::string`, our `DynArray`, `HashTable`, `SinglyLinkedList` and `Stack`. Notice that `Repository.h` shows the whole structure of the system at one glance.

**Lines 12–17**

```cpp
12 | struct Commit {
13 |     int id = 0;
14 |     long long timestamp = 0;
15 |     std::string message;
16 |     DynArray<std::string> files;  // names of every file in this commit's snapshot
17 | };
```

**`Commit` — the record stored in the linked list and pointed to by the hash table.**

* `id` – 1, 2, 3 … (`= 0` is a default value).
* `timestamp` – creation time in seconds since 1970 (`long long` is big enough for any date).
* `message` – the user's text.
* `files` – a list of the *names* of every file in this commit's snapshot (not their contents; the contents live on disk in `.minigit/commits/<id>/`).

**Lines 19–22**

```cpp
19 | struct FileEntry {
20 |     std::string name;
21 |     std::string content;
22 | };
```

**`FileEntry`** = one file kept in memory: its name and its complete text.

**Line 24**

```cpp
24 | typedef DynArray<FileEntry> WorkState;  // contents of the tracked files at one moment
```

**`WorkState`** = a snapshot of the working files at one moment = an array of `FileEntry`. This is the type of **one item on the rollback stack**. (`typedef` just creates a short alias *(see 2.11)*.)

**Lines 26–28**

```cpp
26 | class Repository {
27 | public:
28 |     explicit Repository(const std::string& rootDir);
```

Start of the class. `explicit Repository(const std::string& rootDir);` is the constructor: it receives the project folder (the current directory) and, if a repository exists there, loads its commits.

**Lines 30–39**

```cpp
30 |     int init();
31 |     int add(const DynArray<std::string>& names);
32 |     int commit(const std::string& message);
33 |     int log(bool oldestFirst, bool byTime);
34 |     int status();
35 |     int find(const std::string& id);
36 |     int restore(const std::string& id);
37 |     int diff(const std::string& id1, const std::string& id2, const std::string& filename);
38 |     int rollback();
39 |     int debug(const std::string& what);
```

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

**Lines 41–55**

```cpp
41 | private:
42 |     bool isRepo() const;
43 |     bool requireRepo() const;
44 |     void loadCommits();
45 |     void loadRollbackStack();
46 |     void saveRollbackState(std::size_t depth, const WorkState& state) const;
47 |     void writeState(const WorkState& state) const;
48 | 
49 |     Commit* latest() const;
50 |     Commit* lookup(const std::string& id);
51 |     bool addOne(const std::string& name);
52 |     DynArray<std::string> workingFiles() const;
53 | 
54 |     std::string commitDir(int id) const;
55 |     std::string rollbackStateDir(std::size_t depth) const;
```

**Private helper functions** (only `Repository` itself calls them):

* `isRepo()` / `requireRepo()` – is there a `.minigit` folder? (`requireRepo` also prints the error message.)
* `loadCommits()` – rebuild list + hash table from disk.
* `loadRollbackStack()`, `saveRollbackState()`, `writeState()` – move the rollback stack to/from disk and write a saved state back into the working folder.
* `latest()` – the newest commit (or `nullptr`); `lookup(id)` – hash-table search.
* `addOne(name)` – stage a single file; `workingFiles()` – list the visible files in the project folder.
* `commitDir(id)` / `rollbackStateDir(depth)` – build the folder paths.

**Lines 57–66**

```cpp
57 |     std::string root_;
58 |     std::string metaDir_;
59 |     std::string commitsDir_;
60 |     std::string stagingDir_;
61 |     std::string rollbackDir_;
62 | 
63 |     SinglyLinkedList<Commit> history_;  // newest commit at the head
64 |     HashTable<Commit*> index_;          // commit ID string -> commit record
65 |     Stack<WorkState> rollbackStack_;    // saved working states, loaded on demand
66 | };
```

**Data members.** Five path strings: the project folder and the four folders inside `.minigit` (`metaDir_`, `commitsDir_`, `stagingDir_`, `rollbackDir_`). Then the three data structures:

* `history_` – the **linked list**, newest commit at the head;
* `index_` – the **hash table**: ID string → `Commit*` (a pointer into the list's nodes, so no commit is stored twice);
* `rollbackStack_` – the **stack** of saved `WorkState`s. It is *empty until needed*: only `restore`, `rollback` and `debug stack` call `loadRollbackStack()`.

**Line 68**

```cpp
68 | #endif
```

End of the include guard.


---

## 3.10 Repository.cpp — every command, step by step

*File: `src/Repository.cpp` — 470 lines*

This is the largest file. It is organised in sections, one per command, each marked with a long `// ------` comment. Before reading a section, re-read its command in Part 1. The data structures from 3.1–3.6 appear here in action:

* **linked list** → `loadCommits`, `commit`, `log`, `debug list`
* **hash table** → `loadCommits`, `commit` (insert); `find`, `restore`, `diff` (lookup)
* **stack** → `restore` (push), `rollback` (pop), `debug stack`
* **merge sort** → `commit` (sorting the file list), `log`
* **LCS** → `diff`

**Line 1**

```cpp
  1 | // Repository.cpp - implements every MiniGit Lite command.
```

File comment.

**Lines 2–9**

```cpp
  2 | #include "Repository.h"
  3 | 
  4 | #include <ctime>
  5 | #include <iostream>
  6 | 
  7 | #include "FileUtils.h"
  8 | #include "LCS.h"
  9 | #include "MergeSort.h"
```

Our header first, then `<ctime>` (current time), `<iostream>` (printing with `cout`), and the helper modules `FileUtils`, `LCS` and `MergeSort`.

**Lines 11–12**

```cpp
 11 | using std::cout;
 12 | using std::string;
```

Shortcuts so we can write `cout` and `string` instead of `std::cout` and `std::string` *(see 2.2)*.

**Line 14**

```cpp
 14 | namespace {
```

An **anonymous namespace**: functions declared inside are private to this `.cpp` file. We use it for two tiny helpers that nobody else needs.

**Lines 16–20**

```cpp
 16 | bool contains(const DynArray<string>& list, const string& item) {
 17 |     for (std::size_t i = 0; i < list.size(); ++i)
 18 |         if (list[i] == item) return true;
 19 |     return false;
 20 | }
```

**`contains`** — linear search: is `item` in the list? It checks each element in turn and returns `true` on the first match, otherwise `false` after the loop. O(n). Lists here are short (the files of a project), so a hash table would be overkill.

**Lines 22–29**

```cpp
 22 | string cleanMessage(const string& raw) {
 23 |     string out;
 24 |     for (char c : raw) out += (c == '\n' || c == '\r') ? ' ' : c;
 25 |     std::size_t first = out.find_first_not_of(' ');
 26 |     if (first == string::npos) return "";
 27 |     std::size_t last = out.find_last_not_of(' ');
 28 |     return out.substr(first, last - first + 1);
 29 | }
```

**`cleanMessage`** — tidy a commit message so it fits on **one line** of `metadata.txt`.

1. Copy the text, replacing every newline (`\n` or `\r`) by a space.
2. `find_first_not_of(' ')` finds the first non-space; if there is none the message was blank → return `""`.
3. `find_last_not_of(' ')` finds the last non-space; `substr(first, length)` cuts out the text without leading or trailing spaces.

Without this, a message containing a newline would corrupt the metadata format.

**Line 31**

```cpp
 31 | }  // namespace
```

End of the anonymous namespace.

**Line 33**

```cpp
 33 | // ---------------------------------------------------------------- setup
```

## Section: setup, helpers and loading from disk

**Lines 35–42**

```cpp
 35 | Repository::Repository(const string& rootDir)
 36 |     : root_(rootDir),
 37 |       metaDir_(fu::joinPath(rootDir, ".minigit")),
 38 |       commitsDir_(fu::joinPath(metaDir_, "commits")),
 39 |       stagingDir_(fu::joinPath(metaDir_, "staging")),
 40 |       rollbackDir_(fu::joinPath(metaDir_, "rollback")) {
 41 |     if (isRepo()) loadCommits();  // rebuild the linked list + hash table from disk
 42 | }
```

**Constructor.** Builds all path strings in the initialiser list, e.g. `metaDir_ = root/.minigit`, `commitsDir_ = metaDir_/commits`. Members are initialised in the order they are *declared* in the header, which is why `metaDir_` is ready before `commitsDir_` uses it.

The body: if a repository exists, `loadCommits()` rebuilds the in-memory linked list and hash table. This runs **every time the program starts**, which is how the history survives between runs.

**Line 44**

```cpp
 44 | bool Repository::isRepo() const { return fu::isDirectory(metaDir_); }
```

A repository exists when the `.minigit` folder exists.

**Lines 46–50**

```cpp
 46 | bool Repository::requireRepo() const {
 47 |     if (isRepo()) return true;
 48 |     cout << "error: not a MiniGit repository. Run 'init' first.\n";
 49 |     return false;
 50 | }
```

Guard used at the start of every command except `init`: if there is no repository print a friendly error and return `false`; the command then returns 1 immediately.

**Lines 52–54**

```cpp
 52 | string Repository::commitDir(int id) const {
 53 |     return fu::joinPath(commitsDir_, std::to_string(id));
 54 | }
```

Path of one commit's folder: `.minigit/commits/<id>`. `std::to_string` converts the integer to text.

**Lines 56–58**

```cpp
 56 | string Repository::rollbackStateDir(std::size_t depth) const {
 57 |     return fu::joinPath(rollbackDir_, std::to_string(depth));
 58 | }
```

Path of one saved rollback state: `.minigit/rollback/<depth>`.

**Lines 60–62**

```cpp
 60 | Commit* Repository::latest() const {
 61 |     return history_.head() ? &history_.head()->value : nullptr;
 62 | }
```

The newest commit = the **head** of the linked list (O(1)). `history_.head()` is a node pointer; if it is not null we return the address of the commit stored inside it. An empty history gives `nullptr`.

**Lines 64–67**

```cpp
 64 | Commit* Repository::lookup(const string& id) {
 65 |     Commit** found = index_.find(id);
 66 |     return found ? *found : nullptr;
 67 | }
```

**Hash-table lookup.** `index_.find(id)` returns a pointer to the stored value, and the value itself is a `Commit*`, so `found` is a `Commit**` (pointer to a pointer). If it is null the ID is unknown → return `nullptr`; otherwise `*found` is the `Commit*`. Average O(1).

**Lines 69–74**

```cpp
 69 | DynArray<string> Repository::workingFiles() const {
 70 |     DynArray<string> all = fu::listFiles(root_), visible;
 71 |     for (std::size_t i = 0; i < all.size(); ++i)
 72 |         if (all[i][0] != '.') visible.push_back(all[i]);  // skip hidden files
 73 |     return visible;
 74 | }
```

List the files in the project folder (sorted), but keep only **visible** ones: names whose first character is not `.`. This hides `.minigit` and hidden files. (Only regular files are listed, so the `.minigit` folder would be skipped anyway.)

**Lines 76–79**

```cpp
 76 | // Commits are folders 1, 2, 3 ... each holding metadata.txt:
 77 | //   line 1: id   line 2: timestamp   line 3: message   line 4: file count   then file names
 78 | void Repository::loadCommits() {
 79 |     for (int id = 1; fu::isDirectory(commitDir(id)); ++id) {
```

**`loadCommits`** — the comment describes the on-disk format of `metadata.txt` (see 1.5).

The loop starts at ID 1 and continues while a folder `commits/<id>` exists, so it reads commits 1, 2, 3 … in order and stops at the first missing number.

**Lines 80–83**

```cpp
 80 |         string text;
 81 |         if (!fu::readFile(fu::joinPath(commitDir(id), "metadata.txt"), text)) break;
 82 |         DynArray<string> lines = fu::splitLines(text);
 83 |         if (lines.size() < 4) break;  // incomplete commit: ignore it and stop
```

For each commit: read `metadata.txt` into `text` (stop if unreadable) and split it into lines. Fewer than 4 lines means an incomplete commit (for instance the program was interrupted): ignore it and stop, so a broken commit is never loaded.

**Lines 85–93**

```cpp
 85 |         Commit c;
 86 |         c.id = id;
 87 |         try {
 88 |             c.timestamp = std::stoll(lines[1]);
 89 |         } catch (...) {
 90 |             c.timestamp = 0;
 91 |         }
 92 |         c.message = lines[2];
 93 |         for (std::size_t i = 4; i < lines.size(); ++i) c.files.push_back(lines[i]);
```

Fill a `Commit` record: the ID is the folder number; line 2 is converted to a number with `std::stoll` inside `try/catch` (if the text is corrupt, use 0 instead of crashing); line 3 is the message; lines 5 onwards are the file names (line 4, the count, is not needed because we simply read to the end).

**Lines 95–98**

```cpp
 95 |         Commit* stored = history_.pushFront(c);          // O(1), becomes the new head
 96 |         index_.insert(std::to_string(id), stored);       // O(1) average
 97 |     }
 98 | }
```

**Where the two data structures are filled.**

1. `pushFront(c)` — O(1) insertion at the head of the **linked list**. Because we load commits oldest → newest, the newest ends up at the head. It returns a pointer to the commit *inside the node*.
2. `index_.insert(std::to_string(id), stored)` — add **ID → pointer** to the **hash table**.

**Lines 100–114**

```cpp
100 | void Repository::loadRollbackStack() {
101 |     rollbackStack_.clear();
102 |     for (std::size_t depth = 1; fu::isDirectory(rollbackStateDir(depth)); ++depth) {
103 |         string dir = rollbackStateDir(depth);
104 |         WorkState state;
105 |         DynArray<string> names = fu::listFiles(dir);
106 |         for (std::size_t i = 0; i < names.size(); ++i) {
107 |             FileEntry entry;
108 |             entry.name = names[i];
109 |             fu::readFile(fu::joinPath(dir, names[i]), entry.content);
110 |             state.push_back(entry);
111 |         }
112 |         rollbackStack_.push(state);  // folder 1 ends up at the bottom, highest at the top
113 |     }
114 | }
```

**Rebuild the rollback stack from disk.** Each saved state is a folder `rollback/1`, `rollback/2`, … Start with an empty stack. For each existing folder in order: create an empty `WorkState`, list the files in the folder, read each file's text into a `FileEntry` (name + content), add it to the state, and **push** the state on the stack. Folder 1 is pushed first, so it is at the bottom; the highest number ends up on top.

**Lines 116–121**

```cpp
116 | void Repository::saveRollbackState(std::size_t depth, const WorkState& state) const {
117 |     string dir = rollbackStateDir(depth);
118 |     fu::makeDirs(dir);
119 |     for (std::size_t i = 0; i < state.size(); ++i)
120 |         fu::writeFile(fu::joinPath(dir, state[i].name), state[i].content);
121 | }
```

**Write one state to disk** as the folder `rollback/<depth>`: create it, then write each file's content into it.

**Lines 123–126**

```cpp
123 | void Repository::writeState(const WorkState& state) const {
124 |     for (std::size_t i = 0; i < state.size(); ++i)
125 |         fu::writeFile(fu::joinPath(root_, state[i].name), state[i].content);
126 | }
```

**Write a state into the project folder**, overwriting each file with the saved text. `rollback` uses this.

**Line 128**

```cpp
128 | // ---------------------------------------------------------------- init
```

## Section: init

**Lines 130–141**

```cpp
130 | int Repository::init() {
131 |     if (isRepo()) {
132 |         cout << "error: repository already initialized.\n";
133 |         return 1;
134 |     }
135 |     if (!fu::makeDirs(commitsDir_) || !fu::makeDirs(stagingDir_) || !fu::makeDirs(rollbackDir_)) {
136 |         cout << "error: could not create " << metaDir_ << "\n";
137 |         return 1;
138 |     }
139 |     cout << "Initialized empty MiniGit Lite repository in " << metaDir_ << "\n";
140 |     return 0;
141 | }
```

Refuse if already initialised (return 1). Otherwise create the three folders `commits`, `staging` and `rollback`. `makeDirs` also creates `.minigit` itself as the parent. The `||` chain stops at the first failure and reports an error. On success print a confirmation.

**Line 143**

```cpp
143 | // ---------------------------------------------------------------- add
```

## Section: add

**Lines 145–165**

```cpp
145 | bool Repository::addOne(const string& name) {
146 |     if (!fu::isSafeFilename(name)) {
147 |         cout << "error: '" << name << "' is not a valid file name (use a plain file in this folder).\n";
148 |         return false;
149 |     }
150 |     string content;
151 |     if (!fu::readFile(fu::joinPath(root_, name), content)) {
152 |         cout << "error: file '" << name << "' does not exist.\n";
153 |         return false;
154 |     }
155 |     if (fu::looksBinary(content)) {
156 |         cout << "error: '" << name << "' looks like a binary file; only text files are supported.\n";
157 |         return false;
158 |     }
159 |     if (!fu::writeFile(fu::joinPath(stagingDir_, name), content)) {
160 |         cout << "error: could not stage '" << name << "'.\n";
161 |         return false;
162 |     }
163 |     cout << "staged: " << name << "\n";
164 |     return true;
165 | }
```

**Stage one file.** Four checks, each printing a message and returning `false` on failure:

1. `isSafeFilename` — a plain visible file name.
2. `readFile` — the file exists and can be read.
3. `looksBinary` — only text files are supported.
4. `writeFile` into `.minigit/staging/<name>` — the staged **copy**.

Staging copies the content *at that moment*, as Git does: if you edit the file afterwards, the staged copy stays as it was until you `add` again.

**Lines 167–188**

```cpp
167 | int Repository::add(const DynArray<string>& names) {
168 |     if (!requireRepo()) return 1;
169 |     if (names.empty()) {
170 |         cout << "usage: add <filename> [more files]   (or: add .)\n";
171 |         return 1;
172 |     }
173 |     bool ok = true;
174 |     for (std::size_t i = 0; i < names.size(); ++i) {
175 |         if (names[i] == ".") {
176 |             DynArray<string> all = workingFiles();
177 |             for (std::size_t k = 0; k < all.size(); ++k) {
178 |                 // "add ." quietly skips binary files such as a compiled program
179 |                 string content;
180 |                 if (fu::readFile(fu::joinPath(root_, all[k]), content) && fu::looksBinary(content)) continue;
181 |                 if (!addOne(all[k])) ok = false;
182 |             }
183 |         } else if (!addOne(names[i])) {
184 |             ok = false;
185 |         }
186 |     }
187 |     return ok ? 0 : 1;
188 | }
```

**`add` command.** Needs a repository and at least one name (otherwise it prints the usage).

For each name: if it is `.`, stage every visible file in the folder; files that are binary (such as the compiled `minigit` program) are skipped silently so that `add .` stays usable. Otherwise stage that single file. `ok` remembers whether anything failed; the return value is 0 only if everything succeeded.

**Line 190**

```cpp
190 | // ---------------------------------------------------------------- commit
```

## Section: commit — the most important command

**Lines 192–198**

```cpp
192 | int Repository::commit(const string& rawMessage) {
193 |     if (!requireRepo()) return 1;
194 |     string message = cleanMessage(rawMessage);
195 |     if (message.empty()) {
196 |         cout << "error: a commit message is required.\n";
197 |         return 1;
198 |     }
```

**Start of `commit`.** After checking the repository, clean the message and demand it be non-empty.

**Lines 199–203**

```cpp
199 |     DynArray<string> staged = fu::listFiles(stagingDir_);
200 |     if (staged.empty()) {
201 |         cout << "Nothing to commit: the staging area is empty. Use 'add' first.\n";
202 |         return 1;
203 |     }
```

List the staged files. If there are none, report "Nothing to commit". `prev` is the latest existing commit (`nullptr` for the very first commit).

**Line 205**

```cpp
205 |     Commit* prev = latest();
```

`prev` — the previous snapshot, needed for the full-snapshot rule.

**Lines 207–215**

```cpp
207 |     // Is any staged file actually different from the previous snapshot?
208 |     bool changed = false;
209 |     for (std::size_t i = 0; i < staged.size() && !changed; ++i) {
210 |         string now, before;
211 |         fu::readFile(fu::joinPath(stagingDir_, staged[i]), now);
212 |         if (prev == nullptr || !contains(prev->files, staged[i]) ||
213 |             !fu::readFile(fu::joinPath(commitDir(prev->id), staged[i]), before) || before != now)
214 |             changed = true;
215 |     }
```

**Detect whether anything really changed.** For each staged file, read its text (`now`). It counts as a change if: there is no previous commit, **or** the file is new to the snapshot, **or** the previous copy cannot be read, **or** its text differs (`before != now`). The loop stops at the first difference (`&& !changed`). The `||` chain is evaluated left to right and stops early; the `readFile` call inside it fills `before` as a side effect when the earlier tests are false.

**Lines 216–220**

```cpp
216 |     if (!changed) {
217 |         for (std::size_t i = 0; i < staged.size(); ++i) fu::removeAll(fu::joinPath(stagingDir_, staged[i]));
218 |         cout << "Nothing to commit: staged files are identical to the last commit.\n";
219 |         return 1;
220 |     }
```

If every staged file is identical to the last commit, do not create an empty commit: clear the staging area, print a message and return 1. (This is the "identical file versions" edge case from the proposal.)

**Lines 222–227**

```cpp
222 |     Commit c;
223 |     c.id = prev ? prev->id + 1 : 1;
224 |     c.timestamp = static_cast<long long>(std::time(nullptr));
225 |     c.message = message;
226 |     string dir = commitDir(c.id);
227 |     fu::makeDirs(dir);
```

**Create the new commit record.** ID = previous ID + 1 (or 1). `std::time(nullptr)` gives the current time in seconds. Then create the folder `commits/<id>`.

**Lines 229–236**

```cpp
229 |     // Step 1: start from the previous full snapshot.
230 |     if (prev != nullptr) {
231 |         for (std::size_t i = 0; i < prev->files.size(); ++i) {
232 |             fu::copyFileOverwrite(fu::joinPath(commitDir(prev->id), prev->files[i]),
233 |                                   fu::joinPath(dir, prev->files[i]));
234 |             c.files.push_back(prev->files[i]);
235 |         }
236 |     }
```

**Step 1 – start from the previous full snapshot.** Copy every file of the previous commit into the new folder and remember its name in `c.files`. This is why files you did not stage do not disappear from later commits.

**Lines 237–242**

```cpp
237 |     // Step 2: apply the staged additions / modifications on top.
238 |     for (std::size_t i = 0; i < staged.size(); ++i) {
239 |         fu::copyFileOverwrite(fu::joinPath(stagingDir_, staged[i]), fu::joinPath(dir, staged[i]));
240 |         if (!contains(c.files, staged[i])) c.files.push_back(staged[i]);
241 |     }
242 |     mergeSort(c.files, [](const string& x, const string& y) { return x < y; });
```

**Step 2 – overlay the staged files.** Copy each staged file into the new folder, **overwriting** an older copy of the same name. If it is a brand-new name add it to `c.files`. Then sort `c.files` alphabetically with **merge sort** so the metadata is in a predictable order.

**Lines 244–248**

```cpp
244 |     // Step 3: write metadata LAST, so a half-written commit is never loaded.
245 |     string meta = std::to_string(c.id) + "\n" + std::to_string(c.timestamp) + "\n" + c.message + "\n" +
246 |                   std::to_string(c.files.size()) + "\n";
247 |     for (std::size_t i = 0; i < c.files.size(); ++i) meta += c.files[i] + "\n";
248 |     fu::writeFile(fu::joinPath(dir, "metadata.txt"), meta);
```

**Step 3 – write `metadata.txt` last.** Build the text exactly as in the format of 1.5: ID, timestamp, message, file count, then one file name per line (`+=` appends to a string, `"\n"` ends a line). Writing it **last** is deliberate: `loadCommits` ignores folders without complete metadata, so a crash in the middle of a commit cannot leave a half-valid commit.

**Lines 250–258**

```cpp
250 |     // Step 4: empty the staging area and update the in-memory structures.
251 |     for (std::size_t i = 0; i < staged.size(); ++i) fu::removeAll(fu::joinPath(stagingDir_, staged[i]));
252 |     Commit* stored = history_.pushFront(c);
253 |     index_.insert(std::to_string(c.id), stored);
254 | 
255 |     cout << "[commit " << c.id << "] " << c.message << "\n"
256 |          << "  " << staged.size() << " file(s) staged, " << c.files.size() << " file(s) in snapshot\n";
257 |     return 0;
258 | }
```

**Step 4 – finish.** Delete the staged copies (the staging area is now empty). Then update the in-memory structures — `pushFront` into the **linked list** and `insert` into the **hash table** — so that later commands in the same run see the commit. Finally print a summary.

**Line 260**

```cpp
260 | // ---------------------------------------------------------------- log
```

## Section: log

**Lines 262–267**

```cpp
262 | int Repository::log(bool oldestFirst, bool byTime) {
263 |     if (!requireRepo()) return 1;
264 |     if (history_.size() == 0) {
265 |         cout << "No commits yet.\n";
266 |         return 0;
267 |     }
```

If there are no commits print a message and succeed (return 0, because it is not an error).

**Lines 268–271**

```cpp
268 |     // Copy pointers into a temporary array; the real linked list is never reordered.
269 |     DynArray<Commit*> view;
270 |     for (SinglyLinkedList<Commit>::Node* n = history_.head(); n != nullptr; n = n->next)
271 |         view.push_back(&n->value);
```

**Make a temporary view.** Walk the linked list from the head (`n = n->next`) and push a **pointer** to each commit into a `DynArray<Commit*>`. Sorting this array leaves the real history untouched. The array initially holds newest → oldest.

**Lines 273–277**

```cpp
273 |     mergeSort(view, [=](Commit* x, Commit* y) {
274 |         if (byTime && x->timestamp != y->timestamp)
275 |             return oldestFirst ? x->timestamp < y->timestamp : x->timestamp > y->timestamp;
276 |         return oldestFirst ? x->id < y->id : x->id > y->id;  // also breaks timestamp ties
277 |     });
```

**Sort with merge sort and a lambda comparator.** `[=]` copies `oldestFirst` and `byTime` into the lambda *(see 2.8)*. For two commits `x` and `y`:

* If sorting by time and the timestamps differ: oldest-first means "earlier time first", otherwise "later time first".
* Otherwise (sorting by ID, **or** equal timestamps) compare the IDs the same way. IDs are unique, so the order is always fully determined.

**Lines 279–287**

```cpp
279 |     for (std::size_t i = 0; i < view.size(); ++i) {
280 |         const Commit& c = *view[i];
281 |         cout << "commit " << c.id << "\n"
282 |              << "Date:   " << fu::formatTime(c.timestamp) << "\n"
283 |              << "    " << c.message << "\n"
284 |              << "    (" << c.files.size() << " file(s))\n\n";
285 |     }
286 |     return 0;
287 | }
```

**Print** each commit: ID, formatted date, message and the number of files. `*view[i]` follows the pointer to the commit; the `const Commit&` is a read-only alias.

**Line 289**

```cpp
289 | // ---------------------------------------------------------------- status
```

## Section: status

**Lines 291–295**

```cpp
291 | int Repository::status() {
292 |     if (!requireRepo()) return 1;
293 |     Commit* head = latest();
294 |     DynArray<string> staged = fu::listFiles(stagingDir_);
295 |     DynArray<string> work = workingFiles();
```

Gather the information: the newest commit (`head`), the staged files and the visible working files. The four `...Out` arrays collect the text lines for each category.

**Line 296**

```cpp
296 |     DynArray<string> stagedOut, modifiedOut, deletedOut, untrackedOut;
```

Declares the four output lists (staged, modified, deleted, untracked).

**Lines 298–305**

```cpp
298 |     for (std::size_t i = 0; i < staged.size(); ++i) {
299 |         bool tracked = head && contains(head->files, staged[i]);
300 |         string label = staged[i] + (tracked ? " (modified)" : " (new file)");
301 |         string s, w;
302 |         fu::readFile(fu::joinPath(stagingDir_, staged[i]), s);
303 |         if (fu::readFile(fu::joinPath(root_, staged[i]), w) && w != s) label += " - changed again since staging";
304 |         stagedOut.push_back(label);
305 |     }
```

**Staged files.** A file is *tracked* if the last commit contains it; the label says "(modified)" for tracked files and "(new file)" otherwise. Then compare the staged copy with the file in the project folder: if they differ you edited it after staging, and we add a warning to the label.

**Lines 306–315**

```cpp
306 |     if (head != nullptr) {
307 |         for (std::size_t i = 0; i < head->files.size(); ++i) {
308 |             const string& f = head->files[i];
309 |             if (contains(staged, f)) continue;
310 |             string committed, current;
311 |             fu::readFile(fu::joinPath(commitDir(head->id), f), committed);
312 |             if (!contains(work, f)) deletedOut.push_back(f);
313 |             else if (fu::readFile(fu::joinPath(root_, f), current) && current != committed) modifiedOut.push_back(f);
314 |         }
315 |     }
```

**Modified and deleted files.** Only tracked files are examined (those in the last commit), and staged ones are skipped (`continue`; already reported). For each: if it is missing from the folder → **Deleted**; otherwise compare its content with the committed copy and if it differs → **Modified (not staged)**.

**Lines 316–317**

```cpp
316 |     for (std::size_t i = 0; i < work.size(); ++i)
317 |         if (!(head && contains(head->files, work[i])) && !contains(staged, work[i])) untrackedOut.push_back(work[i]);
```

**Untracked files.** A working file that is neither in the last commit nor staged. The condition `!(head && contains(head->files, work[i]))` reads "not (there is a commit and it contains this file)".

**Lines 319–320**

```cpp
319 |     if (head) cout << "Latest commit: " << head->id << " - " << head->message << "\n";
320 |     else      cout << "No commits yet.\n";
```

**Print the report.** First line: the latest commit (or "No commits yet").

**Lines 322–334**

```cpp
322 |     struct Section { const char* title; const DynArray<string>* items; };
323 |     Section sections[4] = {{"Staged", &stagedOut}, {"Modified (not staged)", &modifiedOut},
324 |                            {"Deleted", &deletedOut}, {"Untracked", &untrackedOut}};
325 |     bool any = false;
326 |     for (const Section& sec : sections) {
327 |         if (sec.items->empty()) continue;
328 |         any = true;
329 |         cout << sec.title << ":\n";
330 |         for (std::size_t i = 0; i < sec.items->size(); ++i) cout << "  " << (*sec.items)[i] << "\n";
331 |     }
332 |     if (!any) cout << "Nothing to report: the working folder matches the last commit.\n";
333 |     return 0;
334 | }
```

A small local `struct` pairs a heading with a pointer to its list, and an array of four sections lets one loop print all of them. Empty categories are skipped; if all four were empty (`any` is false) we print that the folder matches the last commit.

**Line 336**

```cpp
336 | // ---------------------------------------------------------------- find
```

## Section: find

**Lines 338–353**

```cpp
338 | int Repository::find(const string& id) {
339 |     if (!requireRepo()) return 1;
340 |     Commit* c = lookup(id);
341 |     if (c == nullptr) {
342 |         cout << "error: no commit with ID '" << id << "'.\n";
343 |         return 1;
344 |     }
345 |     cout << "commit " << c->id << "\n"
346 |          << "Date:   " << fu::formatTime(c->timestamp) << "\n"
347 |          << "    " << c->message << "\n"
348 |          << "Files in snapshot:\n";
349 |     for (std::size_t i = 0; i < c->files.size(); ++i) cout << "  " << c->files[i] << "\n";
350 |     cout << "(hash lookup examined " << index_.lastSteps() << " chain node(s); table holds "
351 |          << index_.size() << " commit(s) in " << index_.capacity() << " buckets)\n";
352 |     return 0;
353 | }
```

**Look up a commit by ID using the hash table.** `lookup` returns the commit or `nullptr` (unknown ID, e.g. `99` or `abc` → error, return 1). Otherwise print its details and file list. The last line prints `index_.lastSteps()` — the number of chain nodes the lookup examined (usually 1) — plus the table's size and bucket count. It is the proof, for the demonstration, that the lookup did not scan the history.

**Line 355**

```cpp
355 | // ---------------------------------------------------------------- restore / rollback
```

## Section: restore and rollback — the stack in action

**Lines 357–364**

```cpp
357 | int Repository::restore(const string& id) {
358 |     if (!requireRepo()) return 1;
359 |     Commit* target = lookup(id);
360 |     if (target == nullptr) {
361 |         cout << "error: no commit with ID '" << id << "'.\n";
362 |         return 1;
363 |     }
364 |     Commit* head = latest();
```

**Start of `restore`.** Find the target commit with the hash table (error if unknown). `head` is the newest commit: the set of currently tracked files.

**Lines 366–375**

```cpp
366 |     // Save the current state of the tracked files so 'rollback' can undo this restore.
367 |     WorkState before;
368 |     for (std::size_t i = 0; i < head->files.size(); ++i) {
369 |         FileEntry entry;
370 |         entry.name = head->files[i];
371 |         if (fu::readFile(fu::joinPath(root_, entry.name), entry.content)) before.push_back(entry);
372 |     }
373 |     loadRollbackStack();
374 |     rollbackStack_.push(before);
375 |     saveRollbackState(rollbackStack_.size(), before);
```

**Save the present state first.** Build a `WorkState` called `before` holding the *current* content of every tracked file that exists in the project folder (files are tracked in later commits too, so using the newest commit's list covers all of them). Then:

1. `loadRollbackStack()` – load the stack saved by earlier runs;
2. `rollbackStack_.push(before)` – **push** the new state (O(1) plus the copying cost);
3. `saveRollbackState(size, before)` – write it to `rollback/<size>` so it survives after this program run ends.

**Lines 377–384**

```cpp
377 |     for (std::size_t i = 0; i < target->files.size(); ++i) {
378 |         const string& f = target->files[i];
379 |         fu::copyFileOverwrite(fu::joinPath(commitDir(target->id), f), fu::joinPath(root_, f));
380 |     }
381 |     cout << "Restored " << target->files.size() << " file(s) from commit " << target->id
382 |          << ". (Use 'rollback' to undo.)\n";
383 |     return 0;
384 | }
```

**Do the restore.** Copy every file of the target commit's snapshot over the file with the same name in the project folder. Files that exist only in a later commit are left alone (we never delete user files). Print a confirmation and a hint about `rollback`.

**Lines 386–399**

```cpp
386 | int Repository::rollback() {
387 |     if (!requireRepo()) return 1;
388 |     loadRollbackStack();
389 |     std::size_t depth = rollbackStack_.size();
390 |     WorkState state;
391 |     if (!rollbackStack_.pop(state)) {
392 |         cout << "Nothing to roll back: the rollback stack is empty.\n";
393 |         return 1;
394 |     }
395 |     writeState(state);
396 |     fu::removeAll(rollbackStateDir(depth));
397 |     cout << "Rolled back " << state.size() << " file(s) to the state saved before the last restore.\n";
398 |     return 0;
399 | }
```

**Undo the last restore.** Load the stack, remember its depth, **pop** the top state (if the stack is empty report it and return 1), write the state's files back into the project folder, and delete the folder `rollback/<depth>` so the disk matches the stack. Last restore undone first = LIFO.

**Line 401**

```cpp
401 | // ---------------------------------------------------------------- diff
```

## Section: diff — LCS in action

**Lines 403–414**

```cpp
403 | int Repository::diff(const string& id1, const string& id2, const string& filename) {
404 |     if (!requireRepo()) return 1;
405 |     Commit* c1 = lookup(id1);
406 |     Commit* c2 = lookup(id2);
407 |     if (c1 == nullptr || c2 == nullptr) {
408 |         cout << "error: no commit with ID '" << (c1 == nullptr ? id1 : id2) << "'.\n";
409 |         return 1;
410 |     }
411 |     if (!fu::isSafeFilename(filename)) {
412 |         cout << "error: '" << filename << "' is not a valid file name.\n";
413 |         return 1;
414 |     }
```

**Check the inputs.** Look up both commits with the hash table; report the first unknown ID. Verify the file name is safe.

**Lines 415–423**

```cpp
415 |     string textA, textB;
416 |     if (!fu::readFile(fu::joinPath(commitDir(c1->id), filename), textA)) {
417 |         cout << "error: '" << filename << "' does not exist in commit " << c1->id << ".\n";
418 |         return 1;
419 |     }
420 |     if (!fu::readFile(fu::joinPath(commitDir(c2->id), filename), textB)) {
421 |         cout << "error: '" << filename << "' does not exist in commit " << c2->id << ".\n";
422 |         return 1;
423 |     }
```

**Read the file from each commit's folder.** If the file does not exist in a commit, say in which one. These are the error cases "file not in commit".

**Lines 425–440**

```cpp
425 |     DiffResult d = diffLines(fu::splitLines(textA), fu::splitLines(textB));
426 |     if (d.added == 0 && d.removed == 0) {
427 |         cout << "Files are identical in commits " << c1->id << " and " << c2->id << ".\n";
428 |         return 0;
429 |     }
430 |     cout << "--- commit " << c1->id << ": " << filename << "\n"
431 |          << "+++ commit " << c2->id << ": " << filename << "\n";
432 |     for (std::size_t i = 0; i < d.lines.size(); ++i) {
433 |         const DiffLine& line = d.lines[i];
434 |         const char* mark = line.op == DiffOp::Added ? "+ " : line.op == DiffOp::Removed ? "- " : "  ";
435 |         cout << mark << line.text << "\n";
436 |     }
437 |     cout << "Summary: " << d.added << " line(s) added, " << d.removed << " removed, "
438 |          << d.lcsLength << " unchanged (LCS length).\n";
439 |     return 0;
440 | }
```

**Compute the diff.** `splitLines` turns each text into a list of lines; `diffLines` (3.6) returns the edit script. If nothing was added or removed, print "Files are identical". Otherwise print a header (`---` old, `+++` new), then each line with a two-character prefix: `+ ` added, `- ` removed, two spaces unchanged. The conditional chain picks the prefix. Finally a summary using `d.added`, `d.removed` and `d.lcsLength`.

**Line 442**

```cpp
442 | // ---------------------------------------------------------------- debug
```

## Section: debug — show the data structures during the demo

**Lines 444–470**

```cpp
444 | int Repository::debug(const string& what) {
445 |     if (!requireRepo()) return 1;
446 |     if (what == "list") {
447 |         cout << "Linked list (head -> tail), " << history_.size() << " node(s):\n  ";
448 |         for (SinglyLinkedList<Commit>::Node* n = history_.head(); n != nullptr; n = n->next)
449 |             cout << "[" << n->value.id << "] -> ";
450 |         cout << "null\n";
451 |     } else if (what == "hash") {
452 |         cout << "Hash table: " << index_.size() << " entries, " << index_.capacity() << " buckets\n";
453 |         DynArray<string> keys;
454 |         for (std::size_t b = 0; b < index_.capacity(); ++b) {
455 |             index_.keysInBucket(b, keys);
456 |             cout << "  bucket " << b << ":";
457 |             for (std::size_t i = 0; i < keys.size(); ++i) cout << " " << keys[i];
458 |             cout << "\n";
459 |         }
460 |     } else if (what == "stack") {
461 |         loadRollbackStack();
462 |         cout << "Rollback stack: " << rollbackStack_.size() << " state(s), top first\n";
463 |         for (std::size_t d = 0; d < rollbackStack_.size(); ++d)
464 |             cout << "  #" << d << (d == 0 ? " (top)" : "") << ": " << rollbackStack_.at(d)->size() << " file(s)\n";
465 |     } else {
466 |         cout << "usage: debug list|hash|stack\n";
467 |         return 1;
468 |     }
469 |     return 0;
470 | }
```

Extra command for the presentation.

* `debug list` walks the **linked list** and prints `[2] -> [1] -> null`.
* `debug hash` prints each **bucket** with the keys inside (using `keysInBucket`), so you can point at collisions and at the load.
* `debug stack` loads the **rollback stack** and prints every saved state from the top (`at(d)` looks `d` steps below the top).
* Anything else prints usage.

**Likely viva questions**

* *Walk me through `commit`.* (Use the four steps above.)
* *Why is the metadata written last?* So an interrupted commit is never loaded.
* *Why does `restore` save a state first?* So it can be undone with `rollback`.
* *How do the list and hash table avoid storing commits twice?* The table stores a pointer into the list's node.
* *Why is the stack stored on disk?* Each command is a new process; memory is lost.


---

## 3.11 main.cpp — the command-line interface

*File: `src/main.cpp` — 84 lines*

`main` is where every C++ program starts. It reads the words the user typed (`argc`/`argv`, *see 2.12*), decides which command was requested, and calls the matching `Repository` method. It contains **no** version-control logic, which is what the "interface layer" means. The value returned by `main` is the program's exit code (0 = success).

**Line 1**

```cpp
 1 | // main.cpp - command-line interface: reads the command and calls the Repository.
```

File comment.

**Lines 2–7**

```cpp
 2 | #include <filesystem>
 3 | #include <iostream>
 4 | #include <string>
 5 | 
 6 | #include "DynArray.h"
 7 | #include "Repository.h"
```

`<filesystem>` gives the current folder; `<iostream>` gives `std::cout`; then our own headers.

**Lines 9–23**

```cpp
 9 | static void printHelp() {
10 |     std::cout <<
11 |         "MiniGit Lite - a simple version control system\n"
12 |         "usage: minigit <command> [arguments]\n\n"
13 |         "  init                          create a repository in the current folder\n"
14 |         "  add <file> [file...] | .      stage text files\n"
15 |         "  commit <message>              save staged files as a new commit\n"
16 |         "  log [--oldest] [--by-time]    show history (newest first by default)\n"
17 |         "  status                        show staged / modified / deleted / untracked files\n"
18 |         "  find <commit-id>              look up one commit\n"
19 |         "  restore <commit-id>           restore tracked files from a commit\n"
20 |         "  diff <id1> <id2> <file>       line diff of one file between two commits\n"
21 |         "  rollback                      undo the most recent restore\n"
22 |         "  debug list|hash|stack         show the internal data structures\n";
23 | }
```

Prints the usage text. `static` limits the function to this file. The long text is made of adjacent string literals: C++ joins `"a" "b"` into one string, so we can write it over many lines. `\n` is a newline.

**Line 25**

```cpp
25 | int main(int argc, char* argv[]) {
```

Entry point. `argc` counts the words including the program name; `argv[0]` is the program name.

**Lines 26–29**

```cpp
26 |     if (argc < 2) {
27 |         printHelp();
28 |         return 1;
29 |     }
```

No command typed → show the help and exit with 1 (an error).

**Lines 30–31**

```cpp
30 |     std::string cmd = argv[1];
31 |     Repository repo(std::filesystem::current_path().string());
```

`cmd` is the first word after the program name, e.g. `"commit"`. Then we build a `Repository` for the **current folder** (`current_path()`): the constructor loads existing commits. Creating it before parsing means every command gets a ready repository.

**Line 33**

```cpp
33 |     if (cmd == "init") return repo.init();
```

Each `if` maps one command word to one method and **returns its result immediately**. `init` needs no arguments.

**Lines 34–38**

```cpp
34 |     if (cmd == "add") {
35 |         DynArray<std::string> names;
36 |         for (int i = 2; i < argc; ++i) names.push_back(argv[i]);
37 |         return repo.add(names);
38 |     }
```

`add`: copy `argv[2]`, `argv[3]`, … into a `DynArray<std::string>` (each `char*` converts to a `std::string`) and pass the list.

**Lines 39–46**

```cpp
39 |     if (cmd == "commit") {
40 |         std::string message;
41 |         for (int i = 2; i < argc; ++i) {
42 |             if (i > 2) message += " ";
43 |             message += argv[i];
44 |         }
45 |         return repo.commit(message);
46 |     }
```

`commit`: join all remaining words with single spaces, so `minigit commit Second commit with spaces` works even without quotes. `if (i > 2)` avoids a space before the first word.

**Lines 47–59**

```cpp
47 |     if (cmd == "log") {
48 |         bool oldest = false, byTime = false;
49 |         for (int i = 2; i < argc; ++i) {
50 |             std::string flag = argv[i];
51 |             if (flag == "--oldest") oldest = true;
52 |             else if (flag == "--by-time") byTime = true;
53 |             else {
54 |                 std::cout << "error: unknown option '" << flag << "'.\n";
55 |                 return 1;
56 |             }
57 |         }
58 |         return repo.log(oldest, byTime);
59 |     }
```

`log`: read the optional flags `--oldest` and `--by-time` (any order); an unknown flag is an error. The two booleans go to `Repository::log`.

**Line 60**

```cpp
60 |     if (cmd == "status") return repo.status();
```

`status` takes no arguments.

**Lines 61–67**

```cpp
61 |     if (cmd == "find" || cmd == "restore") {
62 |         if (argc != 3) {
63 |             std::cout << "usage: " << cmd << " <commit-id>\n";
64 |             return 1;
65 |         }
66 |         return cmd == "find" ? repo.find(argv[2]) : repo.restore(argv[2]);
67 |     }
```

`find` and `restore` share the same argument rule: exactly one more word (so `argc` must be 3). The `? :` then calls the right method.

**Lines 68–74**

```cpp
68 |     if (cmd == "diff") {
69 |         if (argc != 5) {
70 |             std::cout << "usage: diff <id1> <id2> <filename>\n";
71 |             return 1;
72 |         }
73 |         return repo.diff(argv[2], argv[3], argv[4]);
74 |     }
```

`diff` needs exactly three arguments: two commit IDs and a file name (`argc == 5`).

**Lines 75–76**

```cpp
75 |     if (cmd == "rollback") return repo.rollback();
76 |     if (cmd == "debug") return repo.debug(argc >= 3 ? argv[2] : "");
```

`rollback` — no arguments. `debug` passes its sub-command (or an empty string, which prints the usage).

**Lines 77–80**

```cpp
77 |     if (cmd == "help" || cmd == "--help") {
78 |         printHelp();
79 |         return 0;
80 |     }
```

`help`/`--help` print the usage and succeed.

**Lines 81–84**

```cpp
81 |     std::cout << "error: unknown command '" << cmd << "'.\n";
82 |     printHelp();
83 |     return 1;
84 | }
```

Anything else: unknown command error, then the help, exit code 1.


---

## 3.12 tests/test_dsa.cpp — unit tests for every data structure

*File: `tests/test_dsa.cpp` — 167 lines*

A **unit test** runs one small piece of code with known inputs and checks the result. These tests exercise each module *without* the rest of the program, including awkward cases (empty inputs, huge inputs, ties). The program prints how many checks passed; a failure shows the line number.

**Line 1**

```cpp
  1 | // test_dsa.cpp - unit tests for each hand-written data structure / algorithm.
```

File comment.

**Lines 2–14**

```cpp
  2 | #include <algorithm>
  3 | #include <cstdlib>
  4 | #include <iostream>
  5 | #include <string>
  6 | #include <vector>
  7 | 
  8 | #include "DynArray.h"
  9 | #include "FileUtils.h"
 10 | #include "HashTable.h"
 11 | #include "LCS.h"
 12 | #include "LinkedList.h"
 13 | #include "MergeSort.h"
 14 | #include "Stack.h"
```

Includes: `std::sort` and `std::vector` appear **only here, as a reference** to verify our own merge sort. Then all of our modules.

**Line 16**

```cpp
 16 | static int passed = 0, failed = 0;
```

Two counters for passed and failed checks.

**Lines 18–22**

```cpp
 18 | #define CHECK(cond)                                                          \
 19 |     do {                                                                     \
 20 |         if (cond) ++passed;                                                  \
 21 |         else { ++failed; std::cout << "FAIL line " << __LINE__ << ": " #cond "\n"; } \
 22 |     } while (0)
```

A **macro**: `CHECK(x == 3)` expands to an `if` that counts a pass or prints `FAIL line N: x == 3`. `__LINE__` is the line number and `#cond` turns the condition into text. The `do { ... } while (0)` wrapper makes the macro behave like one statement.

**Lines 24–28**

```cpp
 24 | static DynArray<std::string> lines(std::initializer_list<const char*> items) {
 25 |     DynArray<std::string> a;
 26 |     for (const char* s : items) a.push_back(s);
 27 |     return a;
 28 | }
```

Helper: builds a `DynArray<string>` from a list like `{"A", "B"}` to keep the diff tests short.

**Lines 30–46**

```cpp
 30 | static void testDynArray() {
 31 |     DynArray<int> a;
 32 |     CHECK(a.empty());
 33 |     for (int i = 0; i < 100; ++i) a.push_back(i);
 34 |     CHECK(a.size() == 100 && a[0] == 0 && a[99] == 99);
 35 |     DynArray<int> b = a;          // copy constructor: deep copy
 36 |     b[0] = -1;
 37 |     CHECK(a[0] == 0 && b[0] == -1);
 38 |     DynArray<int> c;
 39 |     c = a;                        // copy assignment
 40 |     CHECK(c.size() == 100);
 41 |     a.push_back(a[0]);            // pushing an element of itself while growing
 42 |     CHECK(a[100] == 0);
 43 |     bool threw = false;
 44 |     try { (void)a[1000]; } catch (const std::out_of_range&) { threw = true; }
 45 |     CHECK(threw);
 46 | }
```

Appends 100 items (several growths) and checks size and values; makes a copy and shows that changing the copy leaves the original unchanged (**deep copy**); tests assignment; pushes `a[0]` into `a` itself (the aliasing case from 3.1); and checks that a bad index throws `out_of_range`.

**Lines 48–61**

```cpp
 48 | static void testLinkedList() {
 49 |     SinglyLinkedList<int> list;
 50 |     CHECK(list.size() == 0 && list.head() == nullptr);
 51 |     int* p1 = list.pushFront(1);
 52 |     list.pushFront(2);
 53 |     list.pushFront(3);
 54 |     CHECK(list.size() == 3 && list.head()->value == 3);
 55 |     CHECK(*p1 == 1);  // pointer to an element stays valid after later insertions
 56 |     int* found = list.findIf([](int v) { return v == 2; });
 57 |     CHECK(found != nullptr && *found == 2);
 58 |     CHECK(list.findIf([](int v) { return v == 99; }) == nullptr);
 59 |     list.clear();
 60 |     CHECK(list.size() == 0);
 61 | }
```

`pushFront` order (newest at head), that a pointer returned earlier stays valid after more insertions, `findIf` for an existing and a missing value, and `clear`.

**Lines 63–83**

```cpp
 63 | static void testHashTable() {
 64 |     HashTable<int> t(4);
 65 |     CHECK(t.find("a") == nullptr);
 66 |     t.insert("a", 1);
 67 |     t.insert("b", 2);
 68 |     CHECK(t.find("a") && *t.find("a") == 1);
 69 |     t.insert("a", 10);  // overwrite
 70 |     CHECK(*t.find("a") == 10 && t.size() == 2);
 71 |     for (int i = 0; i < 1000; ++i) t.insert(std::to_string(i), i);  // forces several rehashes
 72 |     bool allFound = true;
 73 |     for (int i = 0; i < 1000; ++i) {
 74 |         int* v = t.find(std::to_string(i));
 75 |         if (!v || *v != i) allFound = false;
 76 |     }
 77 |     CHECK(allFound);
 78 |     CHECK(t.size() == 1002);
 79 |     CHECK(t.size() * 4 <= t.capacity() * 3);  // load factor never above 0.75
 80 |     t.find("500");
 81 |     CHECK(t.lastSteps() >= 1);
 82 |     CHECK(t.find("missing-key") == nullptr);
 83 | }
```

Insert/find/overwrite; then **1000 inserts** to force several rehashes, followed by a check that *every* key is still found; the load factor stays ≤ 0.75 (`size*4 <= cap*3`); `lastSteps` is at least 1 after a hit; a missing key returns null.

**Lines 85–95**

```cpp
 85 | static void testStack() {
 86 |     Stack<int> s;
 87 |     int out = 0;
 88 |     CHECK(s.empty() && !s.pop(out) && s.peek() == nullptr);
 89 |     s.push(1); s.push(2); s.push(3);
 90 |     CHECK(s.size() == 3 && *s.peek() == 3 && *s.at(2) == 1);
 91 |     CHECK(s.pop(out) && out == 3);
 92 |     CHECK(s.pop(out) && out == 2);
 93 |     CHECK(s.pop(out) && out == 1);
 94 |     CHECK(s.empty());
 95 | }
```

Pop/peek on an empty stack fail safely; push 1,2,3 then pop gives 3,2,1 (**LIFO**); `at(2)` reads the bottom element.

**Lines 97–122**

```cpp
 97 | static void testMergeSort() {
 98 |     DynArray<int> a;
 99 |     std::vector<int> ref;
100 |     std::srand(42);
101 |     for (int i = 0; i < 500; ++i) { int v = std::rand() % 100; a.push_back(v); ref.push_back(v); }
102 |     mergeSort(a, [](int x, int y) { return x < y; });
103 |     std::sort(ref.begin(), ref.end());
104 |     bool same = true;
105 |     for (std::size_t i = 0; i < ref.size(); ++i) if (a[i] != ref[i]) same = false;
106 |     CHECK(same);
107 | 
108 |     DynArray<int> empty, one;
109 |     one.push_back(7);
110 |     mergeSort(empty, [](int x, int y) { return x < y; });
111 |     mergeSort(one, [](int x, int y) { return x < y; });
112 |     CHECK(empty.size() == 0 && one[0] == 7);
113 | 
114 |     // Stability: sort pairs by .first only; equal keys must keep their original order.
115 |     DynArray<std::pair<int, int>> pairs;
116 |     for (int i = 0; i < 20; ++i) pairs.push_back({i % 3, i});
117 |     mergeSort(pairs, [](const std::pair<int, int>& x, const std::pair<int, int>& y) { return x.first < y.first; });
118 |     bool stable = true;
119 |     for (std::size_t i = 1; i < pairs.size(); ++i)
120 |         if (pairs[i - 1].first == pairs[i].first && pairs[i - 1].second > pairs[i].second) stable = false;
121 |     CHECK(stable);
122 | }
```

Sorts 500 random numbers and compares with `std::sort`; handles empty and one-item arrays; and tests **stability**: sorting pairs by `.first` only, items with equal keys must remain in original order.

**Lines 124–145**

```cpp
124 | static void testLCS() {
125 |     DiffResult d = diffLines(lines({"A", "B", "C"}), lines({"A", "C", "D"}));
126 |     CHECK(d.lcsLength == 2 && d.added == 1 && d.removed == 1);
127 |     CHECK(d.lines.size() == 4);
128 |     CHECK(d.lines[0].op == DiffOp::Common && d.lines[0].text == "A");
129 |     CHECK(d.lines[1].op == DiffOp::Removed && d.lines[1].text == "B");
130 |     CHECK(d.lines[2].op == DiffOp::Common && d.lines[2].text == "C");
131 |     CHECK(d.lines[3].op == DiffOp::Added && d.lines[3].text == "D");
132 | 
133 |     DiffResult same = diffLines(lines({"x", "y"}), lines({"x", "y"}));
134 |     CHECK(same.added == 0 && same.removed == 0 && same.lcsLength == 2);
135 | 
136 |     DiffResult fromEmpty = diffLines(lines({}), lines({"x", "y"}));
137 |     CHECK(fromEmpty.added == 2 && fromEmpty.removed == 0);
138 |     DiffResult toEmpty = diffLines(lines({"x", "y"}), lines({}));
139 |     CHECK(toEmpty.added == 0 && toEmpty.removed == 2);
140 |     DiffResult bothEmpty = diffLines(lines({}), lines({}));
141 |     CHECK(bothEmpty.lines.size() == 0 && bothEmpty.lcsLength == 0);
142 | 
143 |     DiffResult swap = diffLines(lines({"1", "2", "3", "4"}), lines({"2", "1", "4", "3"}));
144 |     CHECK(swap.lcsLength == 2);
145 | }
```

The worked example `A B C` → `A C D` (LCS 2, one removed, one added, exact order of the script); identical files; empty vs non-empty and both empty; and a swap example whose LCS is 2.

**Lines 147–155**

```cpp
147 | static void testFileUtils() {
148 |     DynArray<std::string> l = fu::splitLines("one\r\ntwo\n\nthree");
149 |     CHECK(l.size() == 4 && l[0] == "one" && l[1] == "two" && l[2] == "" && l[3] == "three");
150 |     CHECK(fu::splitLines("a\n").size() == 1);
151 |     CHECK(fu::splitLines("").size() == 0);
152 |     CHECK(fu::isSafeFilename("notes.txt") && !fu::isSafeFilename("../x") && !fu::isSafeFilename(".hidden"));
153 |     CHECK(fu::looksBinary(std::string("ab\0cd", 5)) && !fu::looksBinary("plain text"));
154 |     CHECK(fu::joinPath("a", "b") == "a/b" && fu::joinPath("a/", "b") == "a/b");
155 | }
```

Line splitting (Windows endings, blank lines, trailing newline, empty text), file-name safety, binary detection and path joining.

**Lines 157–167**

```cpp
157 | int main() {
158 |     testDynArray();
159 |     testLinkedList();
160 |     testHashTable();
161 |     testStack();
162 |     testMergeSort();
163 |     testLCS();
164 |     testFileUtils();
165 |     std::cout << passed << " checks passed, " << failed << " failed\n";
166 |     return failed == 0 ? 0 : 1;
167 | }
```

Run all test functions, print the totals, and return 0 only if no check failed.


---

## 3.13 tests/run_demo.sh — the end-to-end demonstration scenario

*File: `tests/run_demo.sh` — 93 lines*

This **shell script** automates the demo scenario of the proposal (section 8) and its edge cases. It creates a temporary folder, runs real `minigit` commands in it, and checks the printed text and files. Each separate command is a new process, so this also proves that the history is **loaded from disk**.

**Lines 1–3**

```bash
 1 | #!/usr/bin/env bash
 2 | # End-to-end test: follows the demonstration scenario from the proposal (section 8)
 3 | # and the edge cases listed there. Usage: bash tests/run_demo.sh ./minigit
```

The first line says which program runs the script (bash). `set -u` makes the use of an undefined variable an error.

**Line 4**

```bash
 4 | set -u
```

Make undefined variables an error.

**Lines 5–8**

```bash
 5 | BIN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
 6 | WORK="$(mktemp -d)"
 7 | cd "$WORK" || exit 1
 8 | PASS=0; FAIL=0
```

`BIN` = absolute path of the program given as argument (`$1`). Then create a fresh temporary folder `WORK` (`mktemp -d`), enter it, and reset the counters.

**Line 10**

```bash
10 | run() { echo "\$ minigit $*"; OUT="$("$BIN" "$@" 2>&1)"; echo "$OUT" | sed 's/^/    /'; }
```

**`run`** prints the command, runs it, captures output (stdout + stderr) in `OUT`, and shows it indented.

**Lines 11–14**

```bash
11 | expect() {  # expect <description> <pattern in last output>
12 |     if echo "$OUT" | grep -qF -- "$2"; then PASS=$((PASS+1)); echo "  ok: $1"
13 |     else FAIL=$((FAIL+1)); echo "  FAILED: $1 (wanted: $2)"; fi
14 | }
```

**`expect`** checks that the last output contains a text (`grep -qF` = quiet, fixed string) and counts pass/fail.

**Lines 15–18**

```bash
15 | expect_file() {  # expect_file <description> <file> <expected content>
16 |     if [ "$(cat "$2")" = "$3" ]; then PASS=$((PASS+1)); echo "  ok: $1"
17 |     else FAIL=$((FAIL+1)); echo "  FAILED: $1"; fi
18 | }
```

**`expect_file`** checks the exact content of a file.

**Lines 20–21**

```bash
20 | echo "== Edge: commands before init =="
21 | run log;  expect "log needs a repository" "not a MiniGit repository"
```

Edge case: `log` before `init` must give an error.

**Lines 23–30**

```bash
23 | echo "== 1. init with two sample files =="
24 | printf 'line one\nline two\nline three\n' > notes.txt
25 | printf 'int main() {}\n' > main.cpp
26 | run init;             expect "init works" "Initialized empty"
27 | run init;             expect "double init refused" "already initialized"
28 | run status;           expect "files untracked" "Untracked:"
29 | run log;              expect "empty history" "No commits yet"
30 | run commit "empty";   expect "nothing staged" "staging area is empty"
```

Scenario step 1: create two sample files, `init`, then check double `init`, `status`, an empty `log`, and `commit` with nothing staged.

**Lines 32–36**

```bash
32 | echo "== 2. stage + first commit =="
33 | run add nope.txt;     expect "missing file rejected" "does not exist"
34 | run add notes.txt main.cpp; expect "staged" "staged: notes.txt"
35 | run status;           expect "status shows staged" "notes.txt (new file)"
36 | run commit "First commit"; expect "commit 1" "[commit 1] First commit"
```

Step 2: staging a missing file fails; stage both files and make the first commit.

**Lines 38–43**

```bash
38 | echo "== 3. modify, stage, second commit =="
39 | printf 'line one\nline 2 CHANGED\nline three\nline four\n' > notes.txt
40 | run status;           expect "modified detected" "Modified (not staged):"
41 | run add notes.txt
42 | run commit Second commit with spaces; expect "multi-word message" "[commit 2] Second commit with spaces"
43 | run add notes.txt;    run commit "again"; expect "identical file => no commit" "identical to the last commit"
```

Step 3: modify a file, see it as *modified*, stage and commit again (multi-word message), then stage the unchanged file to confirm the *identical version* case.

**Lines 45–55**

```bash
45 | echo "== 4. log and find =="
46 | run log;              expect "newest first" "commit 2"
47 | FIRST_LINE="$(echo "$OUT" | grep -m1 '^commit')"
48 | [ "$FIRST_LINE" = "commit 2" ] && { PASS=$((PASS+1)); echo "  ok: log order newest first"; } || { FAIL=$((FAIL+1)); echo "  FAILED: log order"; }
49 | run log --oldest
50 | FIRST_LINE="$(echo "$OUT" | grep -m1 '^commit')"
51 | [ "$FIRST_LINE" = "commit 1" ] && { PASS=$((PASS+1)); echo "  ok: log --oldest"; } || { FAIL=$((FAIL+1)); echo "  FAILED: log --oldest"; }
52 | run log --by-time;    expect "log --by-time works" "commit 1"
53 | run find 1;           expect "find existing commit" "First commit"
54 | run find 99;          expect "invalid id" "no commit with ID '99'"
55 | run find abc;         expect "non-numeric id" "no commit with ID 'abc'"
```

Step 4: log order (newest first, `--oldest`, `--by-time`) and `find` including invalid IDs.

**Lines 57–65**

```bash
57 | echo "== 5. diff =="
58 | run diff 1 2 notes.txt
59 | expect "removed line"  "- line two"
60 | expect "added line"    "+ line 2 CHANGED"
61 | expect "added line 4"  "+ line four"
62 | expect "LCS summary"   "2 line(s) added, 1 removed, 2 unchanged"
63 | run diff 1 2 main.cpp;      expect "identical versions" "Files are identical"
64 | run diff 1 2 ghost.txt;     expect "missing file in commit" "does not exist in commit 1"
65 | run diff 1 7 notes.txt;     expect "bad commit in diff" "no commit with ID '7'"
```

Step 5: diff shows the expected added/removed lines and summary; identical file, file missing, unknown commit.

**Lines 67–74**

```bash
67 | echo "== 6. restore + rollback =="
68 | run restore 1;        expect "restore ok" "Restored 2 file(s) from commit 1"
69 | expect_file "original contents are back" notes.txt "$(printf 'line one\nline two\nline three')"
70 | run debug stack;      expect "stack has one state" "1 state(s)"
71 | run rollback;         expect "rollback ok" "Rolled back 2 file(s)"
72 | expect_file "rollback returns to latest work" notes.txt "$(printf 'line one\nline 2 CHANGED\nline three\nline four')"
73 | run rollback;         expect "empty stack" "rollback stack is empty"
74 | run restore 5;        expect "restore bad id" "no commit with ID '5'"
```

Step 6: `restore 1` brings back the original text; the stack has 1 state; `rollback` returns to the latest work; a second rollback finds the stack empty; restoring an invalid ID fails.

**Lines 76–78**

```bash
76 | echo "== 7. persistence: every command above is a fresh process =="
77 | run log;              expect "history reloaded from disk" "Second commit with spaces"
78 | run status;           expect "clean tree" "Nothing to report"
```

Step 7: persistence — a fresh process still sees the history and a clean working tree.

**Lines 80–82**

```bash
80 | echo "== 8. DSA views =="
81 | run debug list;       expect "linked list newest first" "[2] -> [1] -> null"
82 | run debug hash;       expect "hash table entries" "2 entries"
```

Step 8: `debug list` and `debug hash` demonstrate the linked list and hash table.

**Lines 84–89**

```bash
84 | echo "== Extra: deleted file + binary file + bad names =="
85 | rm main.cpp
86 | run status;           expect "deleted detected" "Deleted:"
87 | printf 'a\0b' > blob.bin
88 | run add blob.bin;     expect "binary rejected" "binary"
89 | run add ../x;         expect "path rejected" "not a valid file name"
```

Extras: a deleted file, a binary file and an unsafe path are all handled.

**Lines 91–93**

```bash
91 | echo; echo "RESULT: $PASS passed, $FAIL failed"
92 | cd /; rm -rf "$WORK"
93 | [ "$FAIL" -eq 0 ]
```

Print totals, delete the temporary folder, and exit with an error code if anything failed.


---

## 3.14 Makefile — build and test commands

*File: `Makefile` — 20 lines*

`make` reads this file to learn how to compile. Each **rule** is `target: dependencies` followed by an indented command (a TAB). `make` only rebuilds a target when a dependency is newer.

**Lines 1–3**

```makefile
 1 | CXX      := g++
 2 | CXXFLAGS := -std=c++17 -Wall -Wextra -O2
 3 | SRC      := src/main.cpp src/Repository.cpp src/FileUtils.cpp
```

Variables: compiler `g++`; flags `-std=c++17` (language version), `-Wall -Wextra` (show all warnings) and `-O2` (optimise); `SRC` lists the `.cpp` files of the program.

**Line 5**

```makefile
 5 | all: minigit test_dsa
```

`make` alone builds both programs.

**Lines 7–8**

```makefile
 7 | minigit: $(SRC) $(wildcard src/*.h)
 8 | 	$(CXX) $(CXXFLAGS) -o $@ $(SRC)
```

Compile the program from the three `.cpp` files. `$@` means the target name (`minigit`). Header changes trigger a rebuild via `$(wildcard src/*.h)`.

**Lines 10–11**

```makefile
10 | test_dsa: tests/test_dsa.cpp src/FileUtils.cpp $(wildcard src/*.h)
11 | 	$(CXX) $(CXXFLAGS) -Isrc -o $@ tests/test_dsa.cpp src/FileUtils.cpp
```

Compile the unit tests; `-Isrc` lets them find the headers.

**Lines 13–15**

```makefile
13 | test: all
14 | 	./test_dsa
15 | 	bash tests/run_demo.sh ./minigit
```

Run the unit tests and then the end-to-end script.

**Lines 17–18**

```makefile
17 | clean:
18 | 	rm -f minigit test_dsa
```

Delete the built programs.

**Line 20**

```makefile
20 | .PHONY: all test clean
```

Tells `make` that these names are commands, not files.


---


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
