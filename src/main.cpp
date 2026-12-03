// main.cpp - command-line interface: reads the command and calls the Repository.
#include <filesystem>
#include <iostream>
#include <string>

#include "DynArray.h"
#include "Repository.h"

static void printHelp() {
    std::cout <<
        "MiniGit Lite - a simple version control system\n"
        "usage: minigit <command> [arguments]\n\n"
        "  init                          create a repository in the current folder\n"
        "  add <file> [file...] | .      stage text files\n"
        "  commit <message>              save staged files as a new commit\n"
        "  log [--oldest] [--by-time]    show history (newest first by default)\n"
        "  status                        show staged / modified / deleted / untracked files\n"
        "  find <commit-id>              look up one commit\n"
        "  restore <commit-id>           restore tracked files from a commit\n"
        "  diff <id1> <id2> <file>       line diff of one file between two commits\n"
        "  rollback                      undo the most recent restore\n"
        "  debug list|hash|stack         show the internal data structures\n";
}

int main(int argc, char* argv[]) {
    if (argc < 2) {
        printHelp();
        return 1;
    }
    std::string cmd = argv[1];
    Repository repo(std::filesystem::current_path().string());

    if (cmd == "init") return repo.init();
    if (cmd == "add") {
        DynArray<std::string> names;
        for (int i = 2; i < argc; ++i) names.push_back(argv[i]);
        return repo.add(names);
    }
    if (cmd == "commit") {
        std::string message;
        for (int i = 2; i < argc; ++i) {
            if (i > 2) message += " ";
            message += argv[i];
        }
        return repo.commit(message);
    }
    if (cmd == "log") {
        bool oldest = false, byTime = false;
        for (int i = 2; i < argc; ++i) {
            std::string flag = argv[i];
            if (flag == "--oldest") oldest = true;
            else if (flag == "--by-time") byTime = true;
            else {
                std::cout << "error: unknown option '" << flag << "'.\n";
                return 1;
            }
        }
        return repo.log(oldest, byTime);
    }
    if (cmd == "status") return repo.status();
    if (cmd == "find" || cmd == "restore") {
        if (argc != 3) {
            std::cout << "usage: " << cmd << " <commit-id>\n";
            return 1;
        }
        return cmd == "find" ? repo.find(argv[2]) : repo.restore(argv[2]);
    }
    if (cmd == "diff") {
        if (argc != 5) {
            std::cout << "usage: diff <id1> <id2> <filename>\n";
            return 1;
        }
        return repo.diff(argv[2], argv[3], argv[4]);
    }
    if (cmd == "rollback") return repo.rollback();
    if (cmd == "debug") return repo.debug(argc >= 3 ? argv[2] : "");
    if (cmd == "help" || cmd == "--help") {
        printHelp();
        return 0;
    }
    std::cout << "error: unknown command '" << cmd << "'.\n";
    printHelp();
    return 1;
}
