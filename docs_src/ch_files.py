CHAPTERS = []

# =====================================================================
CHAPTERS.append(dict(
    path="src/FileUtils.h",
    title="3.7 FileUtils.h — the file-storage layer (declarations)",
    intro="""
Everything that touches the hard disk goes through the small set of functions declared here. This keeps `Repository` readable: it says *what* to do (`fu::copyFileOverwrite(a, b)`) and not *how*. A **declaration** only states the name, parameters and return type; the **definition** (the body) lives in `FileUtils.cpp`.
""",
    segments=[
        ("// FileUtils.h", "File comment."),
        ("#ifndef FILEUTILS_H", "Include guard *(see 2.1)*."),
        ("#include <string>", "We need `std::string` and our `DynArray` in the declarations."),
        ("namespace fu {", """
Everything is placed in the **namespace** `fu` *(see 2.2)*, so callers write `fu::readFile(...)`. It cannot clash with names in other code.
"""),
        ("bool exists", """
Path tests and folder operations. All return `bool` (`true` = success), and none throw exceptions.

* `exists` – is there a file or folder at this path?
* `isDirectory` – is it a folder?
* `makeDirs` – create the folder *and any missing parent folders* (like `mkdir -p`).
* `removeAll` – delete a file, or a folder with everything in it.
"""),
        ("bool readFile", """
File content operations:

* `readFile(path, out)` – put the **whole file** into the string `out` (an output parameter *(see 2.6)*); returns `false` if the file cannot be opened.
* `writeFile(path, content)` – create/overwrite a file with `content`.
* `copyFileOverwrite(from, to)` – copy one file onto another.
"""),
        ("// Names (not paths)", """
`listFiles(dir)` – returns the **names** of the regular files directly inside a folder, sorted A→Z. Sub-folders are ignored.
"""),
        ("DynArray<std::string> splitLines", """
Text helpers:

* `splitLines` – cut a file's text into a list of lines (needed by the LCS diff).
* `looksBinary` – is this probably not a text file? (contains a zero byte).
* `isSafeFilename` – does the name stay inside the project folder? (blocks `../x`, hidden files, names containing `/`).
"""),
        ("std::string joinPath", """
`joinPath("a", "b")` → `"a/b"`; `formatTime` turns a Unix timestamp into a readable local date such as `2026-11-23 09:45:34`.
"""),
        ("}  // namespace fu", "Closes the namespace."),
        ("#endif", "Ends the include guard."),
    ],
))

# =====================================================================
CHAPTERS.append(dict(
    path="src/FileUtils.cpp",
    title="3.8 FileUtils.cpp — file-storage layer (definitions)",
    intro="""
This file implements the functions declared above using the C++ standard library: `<fstream>` for reading and writing file contents, and `<filesystem>` for folders *(see 2.10)*. Most filesystem functions are called with an `std::error_code ec` argument. If something fails (missing folder, no permission) the code is stored in `ec` instead of throwing an exception, and we turn it into a simple `true/false`.
""",
    segments=[
        ("// FileUtils.cpp", "File comment."),
        ("#include \"FileUtils.h\"", """
First include our own header (this checks that the declarations and definitions match), then the library headers: `<ctime>` for time functions, `<filesystem>` for folders, `<fstream>` for file streams, `<sstream>` for string streams. Finally `MergeSort.h`, because `listFiles` sorts the names.
"""),
        ("namespace fs = std::filesystem;", """
A short alias: from now on `fs::exists` means `std::filesystem::exists`.
"""),
        ("namespace fu {", "Open our namespace so the definitions below match the declarations."),
        ("bool exists(", """
**`exists`.** Declares an error code `ec` and asks the filesystem. The `ec` overload never throws; for a path that does not exist it just returns `false`.
"""),
        ("bool isDirectory(", "**`isDirectory`** — the same pattern with `fs::is_directory`. `Repository::isRepo()` uses it to see whether `.minigit` exists."),
        ("bool makeDirs(", """
**`makeDirs`.** `create_directories` makes every missing folder in the path. `!ec` is `true` when no error occurred; an error code converts to `true` when it holds an error, so `!ec` means success.
"""),
        ("bool removeAll(", "**`removeAll`.** Deletes a file or a whole folder tree. Used to clear the staging area and remove a rollback state."),
        ("bool readFile(", """
**`readFile`** — read a whole file into a string.

1. Open an input stream. `std::ios::binary` reads the bytes exactly as they are (no newline translation).
2. `if (!in) return false;` — a stream converts to `false` when it failed to open.
3. Create an `ostringstream` (a stream that writes into a string).
4. `buffer << in.rdbuf();` pours the entire file buffer into it in one operation — simple and fast.
5. Put the collected text into the caller's `out` and return `true`.
"""),
        ("bool writeFile(", """
**`writeFile`** — write a string to a file.

`std::ios::trunc` empties the file first if it exists (overwrite). After `out << content;` we return whether the stream is still healthy (`static_cast<bool>(out)` — a disk-full error would make it `false`). The file closes automatically when `out` goes out of scope (RAII *(see 2.4)*).
"""),
        ("bool copyFileOverwrite(", """
**`copyFileOverwrite`.** Read the source then write the target. `&&` is short-circuit: if reading fails, writing is skipped and `false` is returned. We copy by reading/writing (rather than `fs::copy_file`) so that the behaviour is the same on every system.
"""),
        ("DynArray<std::string> listFiles", """
**`listFiles`** — names of the files in a folder, alphabetically.

* Line `fs::directory_iterator it(dir, ec), end;` creates an iterator at the first entry and a default-constructed `end` marker. The loop continues while there is no error and `it != end`; `it.increment(ec)` moves to the next entry.
* `is_regular_file` filters out sub-folders. `it->path().filename().string()` extracts just the file name (without the folder part).
* The names come out in arbitrary order (it depends on the operating system), so they are sorted with **our own merge sort** and a lambda `x < y` *(see 2.8)*. That makes `status`, `add .` and all metadata deterministic.
* The `DynArray` is returned by value; thanks to the move constructor *(see 3.1)* nothing is copied.
"""),
        ("DynArray<std::string> splitLines", """
**`splitLines`** — cut text into lines, the input format for the diff.

We scan the text character by character, collecting characters in `current`.

* On `'\\n'` the line is complete. If it ends with `'\\r'` (Windows line ending `\\r\\n`) we remove it so Windows and Linux files compare equal. The line is stored and `current` restarts. Note that an *empty* line is still stored (`lines.push_back(current)` happens even if `current` is empty) — blank lines are real lines.
* Any other character is appended to `current`.
* After the loop, text left in `current` is a last line that had **no** trailing newline; we store it too. A file that ends with `\\n` therefore has no phantom empty last line.

Examples: `"a\\nb"` → 2 lines; `"a\\n"` → 1 line; `""` → 0 lines.
"""),
        ("bool looksBinary(", """
**`looksBinary`.** Text files never contain the byte `0` (`'\\0'`); programs, images and archives almost always do. One match → binary. `add` uses this to reject binary files, which are out of scope for the project.
"""),
        ("bool isSafeFilename(", """
**`isSafeFilename`.** MiniGit only handles plain files in the project folder. We reject an empty name, a name starting with `.` (hidden files, `.minigit`, `..`) and any name with `/` or `\\\\`. This blocks tricks like `add ../../secret` or `diff 1 2 ../x` from reading or writing outside the project.
"""),
        ("std::string joinPath(", """
**`joinPath`.** Glue two path parts with exactly one `/` (and skip the slash if the first part is empty or already ends with one).
"""),
        ("std::string formatTime(", """
**`formatTime`.** A timestamp is a count of seconds since 1 Jan 1970. `std::localtime` converts it to calendar fields (a `std::tm`) in the computer's local time zone; it returns `nullptr` if that fails, which we report as "unknown time". `strftime` prints the fields with a format string: `%Y-%m-%d %H:%M:%S` → `2026-11-23 09:45:34`. `sizeof buf` tells it the buffer size so it cannot overflow.
"""),
        ("}  // namespace fu", "Closes the namespace."),
    ],
    outro="""
**Likely viva questions**

* *Why store files as full copies?* Simplicity: restore is a plain copy.
* *Why binary mode when reading text?* To make copies byte-exact.
* *Why do you reject names with `/`?* So a user cannot make MiniGit read or overwrite files outside the repository folder.
""",
))
