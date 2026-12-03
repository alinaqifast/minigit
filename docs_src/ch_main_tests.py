CHAPTERS = []

CHAPTERS.append(dict(
    path="src/main.cpp",
    title="3.11 main.cpp — the command-line interface",
    intro="""
`main` is where every C++ program starts. It reads the words the user typed (`argc`/`argv`, *see 2.12*), decides which command was requested, and calls the matching `Repository` method. It contains **no** version-control logic, which is what the "interface layer" means. The value returned by `main` is the program's exit code (0 = success).
""",
    segments=[
        ("// main.cpp", "File comment."),
        ("#include <filesystem>", "`<filesystem>` gives the current folder; `<iostream>` gives `std::cout`; then our own headers."),
        ("static void printHelp()", """
Prints the usage text. `static` limits the function to this file. The long text is made of adjacent string literals: C++ joins `"a" "b"` into one string, so we can write it over many lines. `\\n` is a newline.
"""),
        ("int main(int argc", """
Entry point. `argc` counts the words including the program name; `argv[0]` is the program name.
"""),
        ("if (argc < 2)", "No command typed → show the help and exit with 1 (an error)."),
        ("std::string cmd", """
`cmd` is the first word after the program name, e.g. `"commit"`. Then we build a `Repository` for the **current folder** (`current_path()`): the constructor loads existing commits. Creating it before parsing means every command gets a ready repository.
"""),
        ("if (cmd == \"init\")", "Each `if` maps one command word to one method and **returns its result immediately**. `init` needs no arguments."),
        ("if (cmd == \"add\")", """
`add`: copy `argv[2]`, `argv[3]`, … into a `DynArray<std::string>` (each `char*` converts to a `std::string`) and pass the list.
"""),
        ("if (cmd == \"commit\")", """
`commit`: join all remaining words with single spaces, so `minigit commit Second commit with spaces` works even without quotes. `if (i > 2)` avoids a space before the first word.
"""),
        ("if (cmd == \"log\")", """
`log`: read the optional flags `--oldest` and `--by-time` (any order); an unknown flag is an error. The two booleans go to `Repository::log`.
"""),
        ("if (cmd == \"status\")", "`status` takes no arguments."),
        ("if (cmd == \"find\" ||", """
`find` and `restore` share the same argument rule: exactly one more word (so `argc` must be 3). The `? :` then calls the right method.
"""),
        ("if (cmd == \"diff\")", "`diff` needs exactly three arguments: two commit IDs and a file name (`argc == 5`)."),
        ("if (cmd == \"rollback\")", "`rollback` — no arguments. `debug` passes its sub-command (or an empty string, which prints the usage)."),
        ("if (cmd == \"help\"", "`help`/`--help` print the usage and succeed."),
        ("std::cout << \"error: unknown command", "Anything else: unknown command error, then the help, exit code 1."),
    ],
))

CHAPTERS.append(dict(
    path="tests/test_dsa.cpp",
    title="3.12 tests/test_dsa.cpp — unit tests for every data structure",
    intro="""
A **unit test** runs one small piece of code with known inputs and checks the result. These tests exercise each module *without* the rest of the program, including awkward cases (empty inputs, huge inputs, ties). The program prints how many checks passed; a failure shows the line number.
""",
    segments=[
        ("// test_dsa.cpp", "File comment."),
        ("#include <algorithm>", "Includes: `std::sort` and `std::vector` appear **only here, as a reference** to verify our own merge sort. Then all of our modules."),
        ("static int passed", "Two counters for passed and failed checks."),
        ("#define CHECK", """
A **macro**: `CHECK(x == 3)` expands to an `if` that counts a pass or prints `FAIL line N: x == 3`. `__LINE__` is the line number and `#cond` turns the condition into text. The `do { ... } while (0)` wrapper makes the macro behave like one statement.
"""),
        ("static DynArray<std::string> lines(", "Helper: builds a `DynArray<string>` from a list like `{\"A\", \"B\"}` to keep the diff tests short."),
        ("static void testDynArray()", """
Appends 100 items (several growths) and checks size and values; makes a copy and shows that changing the copy leaves the original unchanged (**deep copy**); tests assignment; pushes `a[0]` into `a` itself (the aliasing case from 3.1); and checks that a bad index throws `out_of_range`.
"""),
        ("static void testLinkedList()", """
`pushFront` order (newest at head), that a pointer returned earlier stays valid after more insertions, `findIf` for an existing and a missing value, and `clear`.
"""),
        ("static void testHashTable()", """
Insert/find/overwrite; then **1000 inserts** to force several rehashes, followed by a check that *every* key is still found; the load factor stays ≤ 0.75 (`size*4 <= cap*3`); `lastSteps` is at least 1 after a hit; a missing key returns null.
"""),
        ("static void testStack()", "Pop/peek on an empty stack fail safely; push 1,2,3 then pop gives 3,2,1 (**LIFO**); `at(2)` reads the bottom element."),
        ("static void testMergeSort()", """
Sorts 500 random numbers and compares with `std::sort`; handles empty and one-item arrays; and tests **stability**: sorting pairs by `.first` only, items with equal keys must remain in original order.
"""),
        ("static void testLCS()", """
The worked example `A B C` → `A C D` (LCS 2, one removed, one added, exact order of the script); identical files; empty vs non-empty and both empty; and a swap example whose LCS is 2.
"""),
        ("static void testFileUtils()", "Line splitting (Windows endings, blank lines, trailing newline, empty text), file-name safety, binary detection and path joining."),
        ("int main()", "Run all test functions, print the totals, and return 0 only if no check failed."),
    ],
))

CHAPTERS.append(dict(
    path="tests/run_demo.sh",
    title="3.13 tests/run_demo.sh — the end-to-end demonstration scenario",
    intro="""
This **shell script** automates the demo scenario of the proposal (section 8) and its edge cases. It creates a temporary folder, runs real `minigit` commands in it, and checks the printed text and files. Each separate command is a new process, so this also proves that the history is **loaded from disk**.
""",
    segments=[
        ("#!/usr/bin/env bash", "The first line says which program runs the script (bash). `set -u` makes the use of an undefined variable an error."),
        ("set -u", "Make undefined variables an error."),
        ("BIN=", "`BIN` = absolute path of the program given as argument (`$1`). Then create a fresh temporary folder `WORK` (`mktemp -d`), enter it, and reset the counters."),
        ("run()", "**`run`** prints the command, runs it, captures output (stdout + stderr) in `OUT`, and shows it indented."),
        ("expect()", "**`expect`** checks that the last output contains a text (`grep -qF` = quiet, fixed string) and counts pass/fail."),
        ("expect_file()", "**`expect_file`** checks the exact content of a file."),
        ("echo \"== Edge: commands before init", "Edge case: `log` before `init` must give an error."),
        ("echo \"== 1. init", "Scenario step 1: create two sample files, `init`, then check double `init`, `status`, an empty `log`, and `commit` with nothing staged."),
        ("echo \"== 2.", "Step 2: staging a missing file fails; stage both files and make the first commit."),
        ("echo \"== 3.", "Step 3: modify a file, see it as *modified*, stage and commit again (multi-word message), then stage the unchanged file to confirm the *identical version* case."),
        ("echo \"== 4.", "Step 4: log order (newest first, `--oldest`, `--by-time`) and `find` including invalid IDs."),
        ("echo \"== 5.", "Step 5: diff shows the expected added/removed lines and summary; identical file, file missing, unknown commit."),
        ("echo \"== 6.", "Step 6: `restore 1` brings back the original text; the stack has 1 state; `rollback` returns to the latest work; a second rollback finds the stack empty; restoring an invalid ID fails."),
        ("echo \"== 7.", "Step 7: persistence — a fresh process still sees the history and a clean working tree."),
        ("echo \"== 8.", "Step 8: `debug list` and `debug hash` demonstrate the linked list and hash table."),
        ("echo \"== Extra", "Extras: a deleted file, a binary file and an unsafe path are all handled."),
        ("echo; echo \"RESULT", "Print totals, delete the temporary folder, and exit with an error code if anything failed."),
    ],
))

CHAPTERS.append(dict(
    path="Makefile",
    title="3.14 Makefile — build and test commands",
    intro="""
`make` reads this file to learn how to compile. Each **rule** is `target: dependencies` followed by an indented command (a TAB). `make` only rebuilds a target when a dependency is newer.
""",
    segments=[
        ("CXX", """
Variables: compiler `g++`; flags `-std=c++17` (language version), `-Wall -Wextra` (show all warnings) and `-O2` (optimise); `SRC` lists the `.cpp` files of the program.
"""),
        ("all:", "`make` alone builds both programs."),
        ("minigit:", "Compile the program from the three `.cpp` files. `$@` means the target name (`minigit`). Header changes trigger a rebuild via `$(wildcard src/*.h)`."),
        ("test_dsa:", "Compile the unit tests; `-Isrc` lets them find the headers."),
        ("test:", "Run the unit tests and then the end-to-end script."),
        ("clean:", "Delete the built programs."),
        (".PHONY", "Tells `make` that these names are commands, not files."),
    ],
))
