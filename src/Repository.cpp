// Repository.cpp - implements every MiniGit Lite command.
#include "Repository.h"

#include <ctime>
#include <iostream>

#include "FileUtils.h"
#include "LCS.h"
#include "MergeSort.h"

using std::cout;
using std::string;

namespace {

bool contains(const DynArray<string>& list, const string& item) {
    for (std::size_t i = 0; i < list.size(); ++i)
        if (list[i] == item) return true;
    return false;
}

string cleanMessage(const string& raw) {
    string out;
    for (char c : raw) out += (c == '\n' || c == '\r') ? ' ' : c;
    std::size_t first = out.find_first_not_of(' ');
    if (first == string::npos) return "";
    std::size_t last = out.find_last_not_of(' ');
    return out.substr(first, last - first + 1);
}

}  // namespace

// ---------------------------------------------------------------- setup

Repository::Repository(const string& rootDir)
    : root_(rootDir),
      metaDir_(fu::joinPath(rootDir, ".minigit")),
      commitsDir_(fu::joinPath(metaDir_, "commits")),
      stagingDir_(fu::joinPath(metaDir_, "staging")),
      rollbackDir_(fu::joinPath(metaDir_, "rollback")) {
    if (isRepo()) loadCommits();  // rebuild the linked list + hash table from disk
}

bool Repository::isRepo() const { return fu::isDirectory(metaDir_); }

bool Repository::requireRepo() const {
    if (isRepo()) return true;
    cout << "error: not a MiniGit repository. Run 'init' first.\n";
    return false;
}

string Repository::commitDir(int id) const {
    return fu::joinPath(commitsDir_, std::to_string(id));
}

string Repository::rollbackStateDir(std::size_t depth) const {
    return fu::joinPath(rollbackDir_, std::to_string(depth));
}

Commit* Repository::latest() const {
    return history_.head() ? &history_.head()->value : nullptr;
}

Commit* Repository::lookup(const string& id) {
    Commit** found = index_.find(id);
    return found ? *found : nullptr;
}

DynArray<string> Repository::workingFiles() const {
    DynArray<string> all = fu::listFiles(root_), visible;
    for (std::size_t i = 0; i < all.size(); ++i)
        if (all[i][0] != '.') visible.push_back(all[i]);  // skip hidden files
    return visible;
}

// Commits are folders 1, 2, 3 ... each holding metadata.txt:
//   line 1: id   line 2: timestamp   line 3: message   line 4: file count   then file names
void Repository::loadCommits() {
    for (int id = 1; fu::isDirectory(commitDir(id)); ++id) {
        string text;
        if (!fu::readFile(fu::joinPath(commitDir(id), "metadata.txt"), text)) break;
        DynArray<string> lines = fu::splitLines(text);
        if (lines.size() < 4) break;  // incomplete commit: ignore it and stop

        Commit c;
        c.id = id;
        try {
            c.timestamp = std::stoll(lines[1]);
        } catch (...) {
            c.timestamp = 0;
        }
        c.message = lines[2];
        for (std::size_t i = 4; i < lines.size(); ++i) c.files.push_back(lines[i]);

        Commit* stored = history_.pushFront(c);          // O(1), becomes the new head
        index_.insert(std::to_string(id), stored);       // O(1) average
    }
}

void Repository::loadRollbackStack() {
    rollbackStack_.clear();
    for (std::size_t depth = 1; fu::isDirectory(rollbackStateDir(depth)); ++depth) {
        string dir = rollbackStateDir(depth);
        WorkState state;
        DynArray<string> names = fu::listFiles(dir);
        for (std::size_t i = 0; i < names.size(); ++i) {
            FileEntry entry;
            entry.name = names[i];
            fu::readFile(fu::joinPath(dir, names[i]), entry.content);
            state.push_back(entry);
        }
        rollbackStack_.push(state);  // folder 1 ends up at the bottom, highest at the top
    }
}

void Repository::saveRollbackState(std::size_t depth, const WorkState& state) const {
    string dir = rollbackStateDir(depth);
    fu::makeDirs(dir);
    for (std::size_t i = 0; i < state.size(); ++i)
        fu::writeFile(fu::joinPath(dir, state[i].name), state[i].content);
}

void Repository::writeState(const WorkState& state) const {
    for (std::size_t i = 0; i < state.size(); ++i)
        fu::writeFile(fu::joinPath(root_, state[i].name), state[i].content);
}

// ---------------------------------------------------------------- init

int Repository::init() {
    if (isRepo()) {
        cout << "error: repository already initialized.\n";
        return 1;
    }
    if (!fu::makeDirs(commitsDir_) || !fu::makeDirs(stagingDir_) || !fu::makeDirs(rollbackDir_)) {
        cout << "error: could not create " << metaDir_ << "\n";
        return 1;
    }
    cout << "Initialized empty MiniGit Lite repository in " << metaDir_ << "\n";
    return 0;
}

// ---------------------------------------------------------------- add

bool Repository::addOne(const string& name) {
    if (!fu::isSafeFilename(name)) {
        cout << "error: '" << name << "' is not a valid file name (use a plain file in this folder).\n";
        return false;
    }
    string content;
    if (!fu::readFile(fu::joinPath(root_, name), content)) {
        cout << "error: file '" << name << "' does not exist.\n";
        return false;
    }
    if (fu::looksBinary(content)) {
        cout << "error: '" << name << "' looks like a binary file; only text files are supported.\n";
        return false;
    }
    if (!fu::writeFile(fu::joinPath(stagingDir_, name), content)) {
        cout << "error: could not stage '" << name << "'.\n";
        return false;
    }
    cout << "staged: " << name << "\n";
    return true;
}

int Repository::add(const DynArray<string>& names) {
    if (!requireRepo()) return 1;
    if (names.empty()) {
        cout << "usage: add <filename> [more files]   (or: add .)\n";
        return 1;
    }
    bool ok = true;
    for (std::size_t i = 0; i < names.size(); ++i) {
        if (names[i] == ".") {
            DynArray<string> all = workingFiles();
            for (std::size_t k = 0; k < all.size(); ++k) {
                // "add ." quietly skips binary files such as a compiled program
                string content;
                if (fu::readFile(fu::joinPath(root_, all[k]), content) && fu::looksBinary(content)) continue;
                if (!addOne(all[k])) ok = false;
            }
        } else if (!addOne(names[i])) {
            ok = false;
        }
    }
    return ok ? 0 : 1;
}

// ---------------------------------------------------------------- commit

int Repository::commit(const string& rawMessage) {
    if (!requireRepo()) return 1;
    string message = cleanMessage(rawMessage);
    if (message.empty()) {
        cout << "error: a commit message is required.\n";
        return 1;
    }
    DynArray<string> staged = fu::listFiles(stagingDir_);
    if (staged.empty()) {
        cout << "Nothing to commit: the staging area is empty. Use 'add' first.\n";
        return 1;
    }

    Commit* prev = latest();

    // Is any staged file actually different from the previous snapshot?
    bool changed = false;
    for (std::size_t i = 0; i < staged.size() && !changed; ++i) {
        string now, before;
        fu::readFile(fu::joinPath(stagingDir_, staged[i]), now);
        if (prev == nullptr || !contains(prev->files, staged[i]) ||
            !fu::readFile(fu::joinPath(commitDir(prev->id), staged[i]), before) || before != now)
            changed = true;
    }
    if (!changed) {
        for (std::size_t i = 0; i < staged.size(); ++i) fu::removeAll(fu::joinPath(stagingDir_, staged[i]));
        cout << "Nothing to commit: staged files are identical to the last commit.\n";
        return 1;
    }

    Commit c;
    c.id = prev ? prev->id + 1 : 1;
    c.timestamp = static_cast<long long>(std::time(nullptr));
    c.message = message;
    string dir = commitDir(c.id);
    fu::makeDirs(dir);

    // Step 1: start from the previous full snapshot.
    if (prev != nullptr) {
        for (std::size_t i = 0; i < prev->files.size(); ++i) {
            fu::copyFileOverwrite(fu::joinPath(commitDir(prev->id), prev->files[i]),
                                  fu::joinPath(dir, prev->files[i]));
            c.files.push_back(prev->files[i]);
        }
    }
    // Step 2: apply the staged additions / modifications on top.
    for (std::size_t i = 0; i < staged.size(); ++i) {
        fu::copyFileOverwrite(fu::joinPath(stagingDir_, staged[i]), fu::joinPath(dir, staged[i]));
        if (!contains(c.files, staged[i])) c.files.push_back(staged[i]);
    }
    mergeSort(c.files, [](const string& x, const string& y) { return x < y; });

    // Step 3: write metadata LAST, so a half-written commit is never loaded.
    string meta = std::to_string(c.id) + "\n" + std::to_string(c.timestamp) + "\n" + c.message + "\n" +
                  std::to_string(c.files.size()) + "\n";
    for (std::size_t i = 0; i < c.files.size(); ++i) meta += c.files[i] + "\n";
    fu::writeFile(fu::joinPath(dir, "metadata.txt"), meta);

    // Step 4: empty the staging area and update the in-memory structures.
    for (std::size_t i = 0; i < staged.size(); ++i) fu::removeAll(fu::joinPath(stagingDir_, staged[i]));
    Commit* stored = history_.pushFront(c);
    index_.insert(std::to_string(c.id), stored);

    cout << "[commit " << c.id << "] " << c.message << "\n"
         << "  " << staged.size() << " file(s) staged, " << c.files.size() << " file(s) in snapshot\n";
    return 0;
}

// ---------------------------------------------------------------- log

int Repository::log(bool oldestFirst, bool byTime) {
    if (!requireRepo()) return 1;
    if (history_.size() == 0) {
        cout << "No commits yet.\n";
        return 0;
    }
    // Copy pointers into a temporary array; the real linked list is never reordered.
    DynArray<Commit*> view;
    for (SinglyLinkedList<Commit>::Node* n = history_.head(); n != nullptr; n = n->next)
        view.push_back(&n->value);

    mergeSort(view, [=](Commit* x, Commit* y) {
        if (byTime && x->timestamp != y->timestamp)
            return oldestFirst ? x->timestamp < y->timestamp : x->timestamp > y->timestamp;
        return oldestFirst ? x->id < y->id : x->id > y->id;  // also breaks timestamp ties
    });

    for (std::size_t i = 0; i < view.size(); ++i) {
        const Commit& c = *view[i];
        cout << "commit " << c.id << "\n"
             << "Date:   " << fu::formatTime(c.timestamp) << "\n"
             << "    " << c.message << "\n"
             << "    (" << c.files.size() << " file(s))\n\n";
    }
    return 0;
}

// ---------------------------------------------------------------- status

int Repository::status() {
    if (!requireRepo()) return 1;
    Commit* head = latest();
    DynArray<string> staged = fu::listFiles(stagingDir_);
    DynArray<string> work = workingFiles();
    DynArray<string> stagedOut, modifiedOut, deletedOut, untrackedOut;

    for (std::size_t i = 0; i < staged.size(); ++i) {
        bool tracked = head && contains(head->files, staged[i]);
        string label = staged[i] + (tracked ? " (modified)" : " (new file)");
        string s, w;
        fu::readFile(fu::joinPath(stagingDir_, staged[i]), s);
        if (fu::readFile(fu::joinPath(root_, staged[i]), w) && w != s) label += " - changed again since staging";
        stagedOut.push_back(label);
    }
    if (head != nullptr) {
        for (std::size_t i = 0; i < head->files.size(); ++i) {
            const string& f = head->files[i];
            if (contains(staged, f)) continue;
            string committed, current;
            fu::readFile(fu::joinPath(commitDir(head->id), f), committed);
            if (!contains(work, f)) deletedOut.push_back(f);
            else if (fu::readFile(fu::joinPath(root_, f), current) && current != committed) modifiedOut.push_back(f);
        }
    }
    for (std::size_t i = 0; i < work.size(); ++i)
        if (!(head && contains(head->files, work[i])) && !contains(staged, work[i])) untrackedOut.push_back(work[i]);

    if (head) cout << "Latest commit: " << head->id << " - " << head->message << "\n";
    else      cout << "No commits yet.\n";

    struct Section { const char* title; const DynArray<string>* items; };
    Section sections[4] = {{"Staged", &stagedOut}, {"Modified (not staged)", &modifiedOut},
                           {"Deleted", &deletedOut}, {"Untracked", &untrackedOut}};
    bool any = false;
    for (const Section& sec : sections) {
        if (sec.items->empty()) continue;
        any = true;
        cout << sec.title << ":\n";
        for (std::size_t i = 0; i < sec.items->size(); ++i) cout << "  " << (*sec.items)[i] << "\n";
    }
    if (!any) cout << "Nothing to report: the working folder matches the last commit.\n";
    return 0;
}

// ---------------------------------------------------------------- find

int Repository::find(const string& id) {
    if (!requireRepo()) return 1;
    Commit* c = lookup(id);
    if (c == nullptr) {
        cout << "error: no commit with ID '" << id << "'.\n";
        return 1;
    }
    cout << "commit " << c->id << "\n"
         << "Date:   " << fu::formatTime(c->timestamp) << "\n"
         << "    " << c->message << "\n"
         << "Files in snapshot:\n";
    for (std::size_t i = 0; i < c->files.size(); ++i) cout << "  " << c->files[i] << "\n";
    cout << "(hash lookup examined " << index_.lastSteps() << " chain node(s); table holds "
         << index_.size() << " commit(s) in " << index_.capacity() << " buckets)\n";
    return 0;
}

// ---------------------------------------------------------------- restore / rollback

int Repository::restore(const string& id) {
    if (!requireRepo()) return 1;
    Commit* target = lookup(id);
    if (target == nullptr) {
        cout << "error: no commit with ID '" << id << "'.\n";
        return 1;
    }
    Commit* head = latest();

    // Save the current state of the tracked files so 'rollback' can undo this restore.
    WorkState before;
    for (std::size_t i = 0; i < head->files.size(); ++i) {
        FileEntry entry;
        entry.name = head->files[i];
        if (fu::readFile(fu::joinPath(root_, entry.name), entry.content)) before.push_back(entry);
    }
    loadRollbackStack();
    rollbackStack_.push(before);
    saveRollbackState(rollbackStack_.size(), before);

    for (std::size_t i = 0; i < target->files.size(); ++i) {
        const string& f = target->files[i];
        fu::copyFileOverwrite(fu::joinPath(commitDir(target->id), f), fu::joinPath(root_, f));
    }
    cout << "Restored " << target->files.size() << " file(s) from commit " << target->id
         << ". (Use 'rollback' to undo.)\n";
    return 0;
}

int Repository::rollback() {
    if (!requireRepo()) return 1;
    loadRollbackStack();
    std::size_t depth = rollbackStack_.size();
    WorkState state;
    if (!rollbackStack_.pop(state)) {
        cout << "Nothing to roll back: the rollback stack is empty.\n";
        return 1;
    }
    writeState(state);
    fu::removeAll(rollbackStateDir(depth));
    cout << "Rolled back " << state.size() << " file(s) to the state saved before the last restore.\n";
    return 0;
}

// ---------------------------------------------------------------- diff

int Repository::diff(const string& id1, const string& id2, const string& filename) {
    if (!requireRepo()) return 1;
    Commit* c1 = lookup(id1);
    Commit* c2 = lookup(id2);
    if (c1 == nullptr || c2 == nullptr) {
        cout << "error: no commit with ID '" << (c1 == nullptr ? id1 : id2) << "'.\n";
        return 1;
    }
    if (!fu::isSafeFilename(filename)) {
        cout << "error: '" << filename << "' is not a valid file name.\n";
        return 1;
    }
    string textA, textB;
    if (!fu::readFile(fu::joinPath(commitDir(c1->id), filename), textA)) {
        cout << "error: '" << filename << "' does not exist in commit " << c1->id << ".\n";
        return 1;
    }
    if (!fu::readFile(fu::joinPath(commitDir(c2->id), filename), textB)) {
        cout << "error: '" << filename << "' does not exist in commit " << c2->id << ".\n";
        return 1;
    }

    DiffResult d = diffLines(fu::splitLines(textA), fu::splitLines(textB));
    if (d.added == 0 && d.removed == 0) {
        cout << "Files are identical in commits " << c1->id << " and " << c2->id << ".\n";
        return 0;
    }
    cout << "--- commit " << c1->id << ": " << filename << "\n"
         << "+++ commit " << c2->id << ": " << filename << "\n";
    for (std::size_t i = 0; i < d.lines.size(); ++i) {
        const DiffLine& line = d.lines[i];
        const char* mark = line.op == DiffOp::Added ? "+ " : line.op == DiffOp::Removed ? "- " : "  ";
        cout << mark << line.text << "\n";
    }
    cout << "Summary: " << d.added << " line(s) added, " << d.removed << " removed, "
         << d.lcsLength << " unchanged (LCS length).\n";
    return 0;
}

// ---------------------------------------------------------------- debug

int Repository::debug(const string& what) {
    if (!requireRepo()) return 1;
    if (what == "list") {
        cout << "Linked list (head -> tail), " << history_.size() << " node(s):\n  ";
        for (SinglyLinkedList<Commit>::Node* n = history_.head(); n != nullptr; n = n->next)
            cout << "[" << n->value.id << "] -> ";
        cout << "null\n";
    } else if (what == "hash") {
        cout << "Hash table: " << index_.size() << " entries, " << index_.capacity() << " buckets\n";
        DynArray<string> keys;
        for (std::size_t b = 0; b < index_.capacity(); ++b) {
            index_.keysInBucket(b, keys);
            cout << "  bucket " << b << ":";
            for (std::size_t i = 0; i < keys.size(); ++i) cout << " " << keys[i];
            cout << "\n";
        }
    } else if (what == "stack") {
        loadRollbackStack();
        cout << "Rollback stack: " << rollbackStack_.size() << " state(s), top first\n";
        for (std::size_t d = 0; d < rollbackStack_.size(); ++d)
            cout << "  #" << d << (d == 0 ? " (top)" : "") << ": " << rollbackStack_.at(d)->size() << " file(s)\n";
    } else {
        cout << "usage: debug list|hash|stack\n";
        return 1;
    }
    return 0;
}
