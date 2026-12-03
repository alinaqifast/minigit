// Repository.h - the core logic layer: one public method per CLI command.
#ifndef REPOSITORY_H
#define REPOSITORY_H

#include <string>

#include "DynArray.h"
#include "HashTable.h"
#include "LinkedList.h"
#include "Stack.h"

struct Commit {
    int id = 0;
    long long timestamp = 0;
    std::string message;
    DynArray<std::string> files;  // names of every file in this commit's snapshot
};

struct FileEntry {
    std::string name;
    std::string content;
};

typedef DynArray<FileEntry> WorkState;  // contents of the tracked files at one moment

class Repository {
public:
    explicit Repository(const std::string& rootDir);

    int init();
    int add(const DynArray<std::string>& names);
    int commit(const std::string& message);
    int log(bool oldestFirst, bool byTime);
    int status();
    int find(const std::string& id);
    int restore(const std::string& id);
    int diff(const std::string& id1, const std::string& id2, const std::string& filename);
    int rollback();
    int debug(const std::string& what);

private:
    bool isRepo() const;
    bool requireRepo() const;
    void loadCommits();
    void loadRollbackStack();
    void saveRollbackState(std::size_t depth, const WorkState& state) const;
    void writeState(const WorkState& state) const;

    Commit* latest() const;
    Commit* lookup(const std::string& id);
    bool addOne(const std::string& name);
    DynArray<std::string> workingFiles() const;

    std::string commitDir(int id) const;
    std::string rollbackStateDir(std::size_t depth) const;

    std::string root_;
    std::string metaDir_;
    std::string commitsDir_;
    std::string stagingDir_;
    std::string rollbackDir_;

    SinglyLinkedList<Commit> history_;  // newest commit at the head
    HashTable<Commit*> index_;          // commit ID string -> commit record
    Stack<WorkState> rollbackStack_;    // saved working states, loaded on demand
};

#endif
