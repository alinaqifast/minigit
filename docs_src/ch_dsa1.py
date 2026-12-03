CHAPTERS = []

# =====================================================================
CHAPTERS.append(dict(
    path="src/DynArray.h",
    title="3.1 DynArray.h — a growable array (our own `std::vector`)",
    intro="""
**Concept.** An *array* stores items side by side in memory, which makes `a[i]` instant (O(1)). Its weakness is that its size is fixed when it is created. A **dynamic array** fixes this: it keeps a block of memory with some *capacity*, and when the block is full it allocates a block **twice as big**, copies everything across, and frees the old block.

**Why doubling?** If the array grew by one slot each time, adding *n* items would copy 1+2+3+…+n = O(n²) items. With doubling the copies are n/2 + n/4 + … ≈ n in total, so `push_back` costs **amortised O(1)**: usually O(1), occasionally O(n), but O(1) on average.

**Where it is used.** Everywhere a list of "some number of things" is needed: lines of a file, file names in a folder, the files in a commit, the temporary list that `log` sorts, the LCS table, the contents of a rollback state.

Three numbers describe the object: `data_` (pointer to the block), `size_` (how many items are really stored) and `cap_` (how many fit before growing). Always `size_ <= cap_`.
""",
    segments=[
        ("// DynArray.h", """
A comment naming the file. Comments (`//`) are ignored by the compiler and exist only for humans.
"""),
        ("#ifndef DYNARRAY_H", """
The **include guard** *(see 2.1)*: compile this file's contents only once per program, even if several files include it.
"""),
        ("#include <cstddef>", """
* `<cstddef>` provides `std::size_t`, the unsigned type for sizes and indexes *(see 2.9)*.
* `<stdexcept>` provides `std::out_of_range`, the exception we throw for a bad index.
* `<utility>` provides `std::move` and `std::swap`.
"""),
        ("template <typename T>", """
`template <typename T>` turns the class into a blueprint *(see 2.7)*: `T` is a placeholder for "whatever type the array holds". `class DynArray {` starts the class and `public:` says the following members are the interface that other code may use.
"""),
        ("DynArray() :", """
**Default constructor.** Creates an empty array: no memory yet (`nullptr`), no items (`size_ = 0`), no capacity (`cap_ = 0`). The empty `{}` body is fine because the initialiser list did all the work *(see 2.4)*. Creating an empty array costs nothing, which is good because we create many.
"""),
        ("DynArray(const DynArray& other)", """
**Copy constructor** — makes a *deep copy* (Rule of Three, *see 2.5*).

1. Start as an empty array (line 14).
2. `reserve(other.size_)` allocates exactly enough room for the items to be copied.
3. The loop copies each item **by value** with `=` into our own new memory. For `std::string` this makes independent strings.
4. Finally `size_` is set. We set it *after* copying so the object is never in a half-valid state.

Without this function, `DynArray<int> b = a;` would copy only the pointer; both arrays would share memory and the second destructor would crash with a double free.
"""),
        ("DynArray(DynArray&& other)", """
**Move constructor** — used when the source is a temporary that is about to die (for example, when a function *returns* a `DynArray`, like `listFiles` does). Instead of copying every item we *steal* the pointer and sizes (line 21), then reset the source to the empty state (lines 22-24) so that its destructor frees nothing. `noexcept` promises it never throws, which lets the compiler use it freely. Cost: **O(1)** instead of O(n).
"""),
        ("DynArray& operator=(DynArray other) noexcept", """
**Assignment operator** using the *copy-and-swap* idiom.

The parameter `other` is taken **by value**, so C++ makes the copy (or move) for us before the function even starts. Then we simply `swap` our three members with the copy's. When the function ends, `other` (which now owns our *old* memory) is destroyed and frees it. Benefits: no special case for `a = a`, no leaks, and it is only five lines. `return *this;` returns the object itself so that `a = b = c` works.
"""),
        ("~DynArray()", """
**Destructor.** Runs when the array goes out of scope and frees the block with `delete[]` *(see 2.3)*. If `data_` is `nullptr` (an array that never held anything), `delete[] nullptr` is safe and does nothing. Note that we free the *memory block*, not each item individually: `delete[]` also runs each item's destructor, so strings inside free their own text.
"""),
        ("void push_back", """
**Append an item at the end.** Amortised O(1).

* Line 37: take a **copy** of `value` first. Why? Imagine `a.push_back(a[0])`: `value` is a reference *into this very array*. If we grow the array first, the old block is freed and `value` would point to freed memory. Copying first makes this safe (the unit test `a.push_back(a[0])` checks it).
* Line 38: if the array is full (`size_ == cap_`), grow. The first growth goes to 4; afterwards the capacity doubles (`cap_ * 2`). The `? :` is the conditional operator: `condition ? valueIfTrue : valueIfFalse`.
* Line 39: place the item in the next free slot and then increase `size_` (`size_++` uses the old value as index, then adds 1). `std::move` hands over the string's internal text instead of copying it again.
"""),
        ("void reserve", """
**Make sure there is room for at least `newCap` items.**

* Line 43: if the capacity is already enough, do nothing.
* Line 44: allocate a new block of `newCap` items with `new T[newCap]`. Each item is default-constructed (empty string, 0 …), which is why `T` must have a default constructor.
* Line 45: move the existing items into the new block (O(size)).
* Lines 46-48: free the old block, point to the new one, record the new capacity.
"""),
        ("void assign", """
**Fill the array with `count` copies of `value`.** We use it to create the LCS table of zeros (`t.assign((n+1)*cols, 0)`) and the scratch array of merge sort. It first empties the array (`clear`), reserves space, writes `value` into each slot, and finally sets the size.
"""),
        ("void clear()", """
**Remove all items** by setting `size_` to 0. The memory is kept (capacity unchanged) so refilling the array needs no new allocation. This is O(1).
"""),
        ("T& operator[]", """
**Index operator** so we can write `a[i]`. Two versions:

* The **non-const** version returns `T&` (a reference), which allows `a[i] = 5;` to modify the element.
* The **const** version is used when the array is read-only (e.g. a `const DynArray&` parameter) and returns a `const T&`.

Both first **check the bound**: if `i >= size_` they `throw std::out_of_range`. Unlike a raw C array, a bad index gives a clear error instead of silent memory corruption. Because `i` is unsigned, a "negative" index becomes a huge number and is caught as well.
"""),
        ("std::size_t size() const", """
`size()` returns how many items are stored; `empty()` is true when there are none. Both are `const` (they do not change the array) and O(1).
"""),
        ("private:", """
The **private data**: only the class's own functions may touch these three members. Hiding them (*encapsulation*) means outsiders cannot break the rule `size_ <= cap_`.
"""),
        ("#endif", """
Ends the include guard started on line 2.
"""),
    ],
    outro="""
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
""",
))

# =====================================================================
CHAPTERS.append(dict(
    path="src/LinkedList.h",
    title="3.2 LinkedList.h — singly linked list (commit history)",
    intro="""
**Concept.** A linked list is a chain of **nodes**. Each node holds one value and a pointer `next` to the following node; the last node's `next` is `nullptr`. The list itself remembers only the **head** (first node).

```
head ──► [ commit 3 | • ]──► [ commit 2 | • ]──► [ commit 1 | null ]
```

**Compared with an array:** inserting at the front is O(1) (no shifting), but there is no `a[i]`: reaching the *i*-th node means walking *i* steps, so searching is O(n).

**Where it is used.** `Repository` keeps one `SinglyLinkedList<Commit>`. Every new commit is pushed at the **head**, so the list is naturally ordered **newest → oldest**, which is exactly the order `log` shows by default.
""",
    segments=[
        ("// LinkedList.h", "Header comment (two lines) and the include guard. `<cstddef>` is for `std::size_t`."),
        ("#ifndef LINKEDLIST_H", "Include guard *(see 2.1)*."),
        ("#include <cstddef>", "Brings in `std::size_t`."),
        ("template <typename T>", """
A template *(see 2.7)*: the list can hold any type `T`; MiniGit uses `SinglyLinkedList<Commit>`. Then the class begins and `public:` starts the interface.
"""),
        ("struct Node {", """
The **node**, defined *inside* the list class (a *nested type*), so outside code writes `SinglyLinkedList<Commit>::Node`.

* `T value;` – the stored item (here a whole `Commit`, copied into the node).
* `Node* next;` – pointer to the next node, `nullptr` at the end.
* The constructor takes a value and the next pointer and fills both members through the initialiser list.

It is a `struct`, so its members are public by default, because the list and `Repository` need to walk through nodes.
"""),
        ("SinglyLinkedList() :", """
**Constructor:** an empty list has `head_ == nullptr` and `size_ == 0`.
"""),
        ("SinglyLinkedList(const SinglyLinkedList&) = delete;", """
**Copying is forbidden** *(see 2.5)*. If the list were copied, two lists would own the same nodes and both destructors would free them. `= delete` turns that mistake into a *compile-time error*. Lines 18-19 delete the copy constructor and the copy assignment.
"""),
        ("~SinglyLinkedList()", """
**Destructor** — frees every node by calling `clear()`, so no memory is leaked when the repository object ends.
"""),
        ("// O(1). Returns a pointer", """
**`pushFront` — insert at the head. O(1).**

* Line 24, read right to left: `new Node(value, head_)` creates a node whose `next` is the *old head*; the result becomes the *new head*. Two pointer changes — no matter how long the list is.
* Line 25: count the new node.
* Line 26: return the address of the value *inside* the node (`&head_->value`). Nodes never move in memory, so this pointer stays valid while the list exists. `Repository` stores this pointer in the hash table so the table and the list share **one** `Commit` object instead of two copies.
"""),
        ("// O(n) linear search", """
**`findIf` — search by walking the list. O(n).**

It is itself a template (`Pred` = any callable). It starts at the head and follows `next` until `cur` becomes `nullptr`; for each node it calls `pred(value)`; the first node for which the predicate says `true` wins and a pointer to its value is returned. If nothing matches, it returns `nullptr`. This is the "searching by traversal" the proposal requires, and the slow alternative that the hash table beats.
"""),
        ("Node* head() const", """
Accessors: `head()` lets `Repository` start its own walk (used by `log` and `debug list`); `size()` returns the stored count so we never need to count nodes.
"""),
        ("void clear()", """
**Free every node.** The important detail: save `next` **before** deleting the node (line 42), otherwise after `delete head_` we would read freed memory. Loop until no nodes remain, then reset the size.
"""),
        ("private:", "The list's private state: a pointer to the first node and the node count."),
        ("#endif", "End of the include guard."),
    ],
    outro="""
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
""",
))

# =====================================================================
CHAPTERS.append(dict(
    path="src/HashTable.h",
    title="3.3 HashTable.h — hash table with separate chaining (commit lookup)",
    intro="""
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
""",
    segments=[
        ("// HashTable.h", "Header comment and include guard."),
        ("#ifndef HASHTABLE_H", "Include guard *(see 2.1)*."),
        ("#include <cstddef>", "`std::size_t`, `std::string` for keys, and `DynArray` (used only by the debug helper `keysInBucket`)."),
        ("template <typename V>", """
Template on the **value** type `V` only; keys are always `std::string`. MiniGit uses `V = Commit*`. `public:` begins the interface.
"""),
        ("explicit HashTable(", """
**Constructor.** `initialCapacity` defaults to 8 buckets.

* `explicit` stops accidental conversions such as `HashTable<int> t = 5;`.
* `cap_` is the requested size, but never less than 2 (`cond ? 2 : initialCapacity`) so the modulo is always valid.
* Line 17 allocates the bucket array: `new Entry*[cap_]()` creates `cap_` **pointers to Entry**. The empty parentheses `()` make C++ set every pointer to `nullptr` (all buckets empty). Without them the pointers would contain garbage.
"""),
        ("HashTable(const HashTable&) = delete;", "Copying forbidden, as for the list *(see 2.5)*: two tables would share the same chains."),
        ("~HashTable()", """
**Destructor.** For every bucket, free its chain with `freeChain`, then free the bucket array itself with `delete[]`.
"""),
        ("// Insert a new key", """
**`insert` — average O(1).**

1. Line 28: compute the bucket: `hashKey(key) % cap_`.
2. Lines 29-31: walk that chain. If an entry with the **same key** exists, overwrite its value and return — keys are unique.
3. Line 32: otherwise create a new `Entry{key, value, buckets_[idx]}` whose `next` is the old first entry, and make it the new head of the chain (the same trick as `pushFront`). `Entry{...}` uses *brace initialisation* to fill the three members in order.
4. Line 33: count it.
5. Line 34: `size_ * 4 > cap_ * 3` is the load-factor test `size/cap > 0.75` written with integers (no decimals, no rounding trouble). If true, call `rehash(cap_ * 2)`.
"""),
        ("// Average O(1). Returns nullptr", """
**`find` — average O(1).**

* Same bucket calculation. Before walking, `lastSteps_` is reset to 0; each chain node visited increments it. So after a `find`, `lastSteps()` tells *how many entries were examined* — the `find` command prints this to prove that lookup is not scanning the whole history.
* If the key matches, return a **pointer to the stored value** (`&e->value`) so the caller can read or modify it.
* If the chain ends without a match, return `nullptr` ("not found"). The caller must check for this.
"""),
        ("std::size_t size() const", """
Small read-only getters: number of entries, number of buckets, and the chain-steps counter of the latest `find`.
"""),
        ("// Used by the", """
**`keysInBucket`** copies the keys of one bucket's chain into a `DynArray`. Only the `debug hash` command uses it, to print the table so you can *show* the bucket layout during the demo. `out` is an output parameter *(see 2.6)*.
"""),
        ("private:", "Private section starts. Members declared here are hidden from other code."),
        ("struct Entry {", """
One **chain node**: the key, the stored value, and a pointer to the next entry in the same bucket. It is private because nobody outside needs it.
"""),
        ("// djb2 string hash", """
**The hash function (djb2).** Start from the magic number 5381 and, for each character, compute `h = h*33 + c`.

* `(h << 5) + h` is `h*32 + h = h*33` using a bit shift (a classic speed trick).
* `static_cast<unsigned char>(c)` makes sure the character is read as 0..255 and never negative.
* `size_t` arithmetic simply wraps around on overflow, which is fine for hashing.
* `static` means the function does not use any table data, so it is not tied to an object.

Result: similar strings (`"1"`, `"2"`, `"10"`) still scatter across buckets.
"""),
        ("static void freeChain", """
Frees one chain: remember the next entry, delete the current one, move on (the same safe pattern as the linked list's `clear`).
"""),
        ("// Move every existing entry", """
**`rehash` — grow the table. O(n).**

Why needed? A bucket index is `hash % cap_`. When `cap_` changes, every entry's index changes, so entries must be redistributed.

1. Line 82: allocate a bigger bucket array (all `nullptr`).
2. Walk every old bucket and every entry in it. For each entry, remember `next`, compute its **new** index, and *relink the same entry object* at the head of the new chain (no new allocation, no copying).
3. Free the old bucket array, then adopt the new array and capacity.

Because we double each time, rehashing happens rarely, so `insert` stays O(1) amortised.
"""),
        ("Entry** buckets_;", """
Data members: the bucket array (an array of `Entry*`, hence `Entry**`), the number of buckets, the number of stored entries, and the debugging counter of the last `find`.
"""),
        ("#endif", "End of the include guard."),
    ],
    outro="""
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
""",
))

# =====================================================================
CHAPTERS.append(dict(
    path="src/Stack.h",
    title="3.4 Stack.h — linked stack (rollback states)",
    intro="""
**Concept.** A **stack** is *last-in, first-out* (LIFO), like a pile of plates: you can only add (`push`) or remove (`pop`) at the **top**.

```
push(A) push(B) push(C)          pop() → C      pop() → B
 top → [C]                        top → [B]      top → [A]
       [B]                              [A]
       [A]
```

Our stack is built from linked nodes (new nodes are inserted at the head, which is the top), so every operation is O(1) and there is no capacity limit.

**Where it is used.** Each `restore` first *pushes* the current state of the tracked files. `rollback` *pops* the top state and writes it back. Last restore undone first = exactly the stack rule.
""",
    segments=[
        ("// Stack.h", "Header comment and include guard."),
        ("#ifndef STACK_H", "Include guard *(see 2.1)*."),
        ("#include <cstddef>", "For `std::size_t`."),
        ("template <typename T>", "Template: the stack can hold any `T`. MiniGit uses `Stack<WorkState>`. `public:` starts the interface."),
        ("Stack() :", "Empty stack: `top_` is `nullptr` and the size is 0."),
        ("Stack(const Stack&) = delete;", "Copying is forbidden *(see 2.5)* — two stacks would share nodes. Lines 12-13 delete copy construction and assignment."),
        ("~Stack()", "Destructor frees all nodes by calling `clear()`."),
        ("void push", """
**`push` — O(1).** `new Node{value, top_}` builds a node holding a copy of `value` whose `next` is the current top; it becomes the new top. `++size_` updates the count. (Compare with `pushFront` of the list: the stack *is* a list that only works at the head.)
"""),
        ("bool pop(T& out)", """
**`pop` — O(1).** It returns `true` on success and `false` if there was nothing to pop.

1. Empty check (`top_ == nullptr`): return `false`; `out` is untouched.
2. Remember the old top, copy its value into the caller's `out` (an output parameter *(see 2.6)*).
3. Move `top_` down to the next node, free the old node, decrement the size, return `true`.

We return the value through a parameter instead of as a return value so that "empty" can be reported separately from a valid value.
"""),
        ("const T* peek() const", """
**`peek` — O(1).** Look at the top item without removing it. It returns a pointer to it, or `nullptr` when the stack is empty (`cond ? a : b`). Returning a `const` pointer means the caller can read but not modify the item.
"""),
        ("// depthFromTop 0", """
**`at(depth)` — O(depth).** Looks `depth` steps below the top (0 = the top). A real stack does not allow this, so it is documented as *debug only*: the `debug stack` command uses it to print every saved state without destroying the stack.
"""),
        ("bool empty() const", "`empty()` and `size()`: O(1) getters."),
        ("void clear()", """
**Remove everything.** `T discard;` is a throw-away variable; `while (pop(discard)) {}` pops until `pop` returns `false`. The loop body is empty because the work happens in the condition. Reusing `pop` guarantees nodes are freed the same correct way.
"""),
        ("private:", """
Private section: a nested `Node` (value + pointer to the node below it), the pointer to the top, and the item count.
"""),
        ("#endif", "End of the include guard."),
    ],
    outro="""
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
""",
))
