// FileUtils.h - small helpers for reading/writing files and folders.
#ifndef FILEUTILS_H
#define FILEUTILS_H

#include <string>

#include "DynArray.h"

namespace fu {

bool exists(const std::string& path);
bool isDirectory(const std::string& path);
bool makeDirs(const std::string& path);
bool removeAll(const std::string& path);

bool readFile(const std::string& path, std::string& out);
bool writeFile(const std::string& path, const std::string& content);
bool copyFileOverwrite(const std::string& from, const std::string& to);

// Names (not paths) of the regular files directly inside dir, sorted A-Z.
DynArray<std::string> listFiles(const std::string& dir);

DynArray<std::string> splitLines(const std::string& text);
bool looksBinary(const std::string& content);
bool isSafeFilename(const std::string& name);

std::string joinPath(const std::string& a, const std::string& b);
std::string formatTime(long long timestamp);

}  // namespace fu

#endif
