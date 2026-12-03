// FileUtils.cpp - implementation of the file helpers.
#include "FileUtils.h"

#include <ctime>
#include <filesystem>
#include <fstream>
#include <sstream>

#include "MergeSort.h"

namespace fs = std::filesystem;

namespace fu {

bool exists(const std::string& path) {
    std::error_code ec;
    return fs::exists(path, ec);
}

bool isDirectory(const std::string& path) {
    std::error_code ec;
    return fs::is_directory(path, ec);
}

bool makeDirs(const std::string& path) {
    std::error_code ec;
    fs::create_directories(path, ec);
    return !ec;
}

bool removeAll(const std::string& path) {
    std::error_code ec;
    fs::remove_all(path, ec);
    return !ec;
}

bool readFile(const std::string& path, std::string& out) {
    std::ifstream in(path, std::ios::binary);
    if (!in) return false;
    std::ostringstream buffer;
    buffer << in.rdbuf();
    out = buffer.str();
    return true;
}

bool writeFile(const std::string& path, const std::string& content) {
    std::ofstream out(path, std::ios::binary | std::ios::trunc);
    if (!out) return false;
    out << content;
    return static_cast<bool>(out);
}

bool copyFileOverwrite(const std::string& from, const std::string& to) {
    std::string content;
    return readFile(from, content) && writeFile(to, content);
}

DynArray<std::string> listFiles(const std::string& dir) {
    DynArray<std::string> names;
    std::error_code ec;
    for (fs::directory_iterator it(dir, ec), end; !ec && it != end; it.increment(ec)) {
        if (it->is_regular_file(ec)) names.push_back(it->path().filename().string());
    }
    mergeSort(names, [](const std::string& x, const std::string& y) { return x < y; });
    return names;
}

DynArray<std::string> splitLines(const std::string& text) {
    DynArray<std::string> lines;
    std::string current;
    for (char c : text) {
        if (c == '\n') {
            if (!current.empty() && current.back() == '\r') current.pop_back();
            lines.push_back(current);
            current.clear();
        } else {
            current += c;
        }
    }
    if (!current.empty()) {  // last line without a trailing newline
        if (current.back() == '\r') current.pop_back();
        lines.push_back(current);
    }
    return lines;
}

bool looksBinary(const std::string& content) {
    for (char c : content)
        if (c == '\0') return true;
    return false;
}

bool isSafeFilename(const std::string& name) {
    if (name.empty() || name[0] == '.') return false;
    for (char c : name)
        if (c == '/' || c == '\\') return false;
    return true;
}

std::string joinPath(const std::string& a, const std::string& b) {
    if (a.empty()) return b;
    if (a.back() == '/') return a + b;
    return a + "/" + b;
}

std::string formatTime(long long timestamp) {
    std::time_t t = static_cast<std::time_t>(timestamp);
    std::tm* local = std::localtime(&t);
    if (local == nullptr) return "unknown time";
    char buf[64];
    std::strftime(buf, sizeof buf, "%Y-%m-%d %H:%M:%S", local);
    return buf;
}

}  // namespace fu
