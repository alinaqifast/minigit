// test_dsa.cpp - unit tests for each hand-written data structure / algorithm.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#include "DynArray.h"
#include "FileUtils.h"
#include "HashTable.h"
#include "LCS.h"
#include "LinkedList.h"
#include "MergeSort.h"
#include "Stack.h"

static int passed = 0, failed = 0;

#define CHECK(cond)                                                          \
    do {                                                                     \
        if (cond) ++passed;                                                  \
        else { ++failed; std::cout << "FAIL line " << __LINE__ << ": " #cond "\n"; } \
    } while (0)

static DynArray<std::string> lines(std::initializer_list<const char*> items) {
    DynArray<std::string> a;
    for (const char* s : items) a.push_back(s);
    return a;
}

static void testDynArray() {
    DynArray<int> a;
    CHECK(a.empty());
    for (int i = 0; i < 100; ++i) a.push_back(i);
    CHECK(a.size() == 100 && a[0] == 0 && a[99] == 99);
    DynArray<int> b = a;          // copy constructor: deep copy
    b[0] = -1;
    CHECK(a[0] == 0 && b[0] == -1);
    DynArray<int> c;
    c = a;                        // copy assignment
    CHECK(c.size() == 100);
    a.push_back(a[0]);            // pushing an element of itself while growing
    CHECK(a[100] == 0);
    bool threw = false;
    try { (void)a[1000]; } catch (const std::out_of_range&) { threw = true; }
    CHECK(threw);
}

static void testLinkedList() {
    SinglyLinkedList<int> list;
    CHECK(list.size() == 0 && list.head() == nullptr);
    int* p1 = list.pushFront(1);
    list.pushFront(2);
    list.pushFront(3);
    CHECK(list.size() == 3 && list.head()->value == 3);
    CHECK(*p1 == 1);  // pointer to an element stays valid after later insertions
    int* found = list.findIf([](int v) { return v == 2; });
    CHECK(found != nullptr && *found == 2);
    CHECK(list.findIf([](int v) { return v == 99; }) == nullptr);
    list.clear();
    CHECK(list.size() == 0);
}

static void testHashTable() {
    HashTable<int> t(4);
    CHECK(t.find("a") == nullptr);
    t.insert("a", 1);
    t.insert("b", 2);
    CHECK(t.find("a") && *t.find("a") == 1);
    t.insert("a", 10);  // overwrite
    CHECK(*t.find("a") == 10 && t.size() == 2);
    for (int i = 0; i < 1000; ++i) t.insert(std::to_string(i), i);  // forces several rehashes
    bool allFound = true;
    for (int i = 0; i < 1000; ++i) {
        int* v = t.find(std::to_string(i));
        if (!v || *v != i) allFound = false;
    }
    CHECK(allFound);
    CHECK(t.size() == 1002);
    CHECK(t.size() * 4 <= t.capacity() * 3);  // load factor never above 0.75
    t.find("500");
    CHECK(t.lastSteps() >= 1);
    CHECK(t.find("missing-key") == nullptr);
}

static void testStack() {
    Stack<int> s;
    int out = 0;
    CHECK(s.empty() && !s.pop(out) && s.peek() == nullptr);
    s.push(1); s.push(2); s.push(3);
    CHECK(s.size() == 3 && *s.peek() == 3 && *s.at(2) == 1);
    CHECK(s.pop(out) && out == 3);
    CHECK(s.pop(out) && out == 2);
    CHECK(s.pop(out) && out == 1);
    CHECK(s.empty());
}

static void testMergeSort() {
    DynArray<int> a;
    std::vector<int> ref;
    std::srand(42);
    for (int i = 0; i < 500; ++i) { int v = std::rand() % 100; a.push_back(v); ref.push_back(v); }
    mergeSort(a, [](int x, int y) { return x < y; });
    std::sort(ref.begin(), ref.end());
    bool same = true;
    for (std::size_t i = 0; i < ref.size(); ++i) if (a[i] != ref[i]) same = false;
    CHECK(same);

    DynArray<int> empty, one;
    one.push_back(7);
    mergeSort(empty, [](int x, int y) { return x < y; });
    mergeSort(one, [](int x, int y) { return x < y; });
    CHECK(empty.size() == 0 && one[0] == 7);

    // Stability: sort pairs by .first only; equal keys must keep their original order.
    DynArray<std::pair<int, int>> pairs;
    for (int i = 0; i < 20; ++i) pairs.push_back({i % 3, i});
    mergeSort(pairs, [](const std::pair<int, int>& x, const std::pair<int, int>& y) { return x.first < y.first; });
    bool stable = true;
    for (std::size_t i = 1; i < pairs.size(); ++i)
        if (pairs[i - 1].first == pairs[i].first && pairs[i - 1].second > pairs[i].second) stable = false;
    CHECK(stable);
}

static void testLCS() {
    DiffResult d = diffLines(lines({"A", "B", "C"}), lines({"A", "C", "D"}));
    CHECK(d.lcsLength == 2 && d.added == 1 && d.removed == 1);
    CHECK(d.lines.size() == 4);
    CHECK(d.lines[0].op == DiffOp::Common && d.lines[0].text == "A");
    CHECK(d.lines[1].op == DiffOp::Removed && d.lines[1].text == "B");
    CHECK(d.lines[2].op == DiffOp::Common && d.lines[2].text == "C");
    CHECK(d.lines[3].op == DiffOp::Added && d.lines[3].text == "D");

    DiffResult same = diffLines(lines({"x", "y"}), lines({"x", "y"}));
    CHECK(same.added == 0 && same.removed == 0 && same.lcsLength == 2);

    DiffResult fromEmpty = diffLines(lines({}), lines({"x", "y"}));
    CHECK(fromEmpty.added == 2 && fromEmpty.removed == 0);
    DiffResult toEmpty = diffLines(lines({"x", "y"}), lines({}));
    CHECK(toEmpty.added == 0 && toEmpty.removed == 2);
    DiffResult bothEmpty = diffLines(lines({}), lines({}));
    CHECK(bothEmpty.lines.size() == 0 && bothEmpty.lcsLength == 0);

    DiffResult swap = diffLines(lines({"1", "2", "3", "4"}), lines({"2", "1", "4", "3"}));
    CHECK(swap.lcsLength == 2);
}

static void testFileUtils() {
    DynArray<std::string> l = fu::splitLines("one\r\ntwo\n\nthree");
    CHECK(l.size() == 4 && l[0] == "one" && l[1] == "two" && l[2] == "" && l[3] == "three");
    CHECK(fu::splitLines("a\n").size() == 1);
    CHECK(fu::splitLines("").size() == 0);
    CHECK(fu::isSafeFilename("notes.txt") && !fu::isSafeFilename("../x") && !fu::isSafeFilename(".hidden"));
    CHECK(fu::looksBinary(std::string("ab\0cd", 5)) && !fu::looksBinary("plain text"));
    CHECK(fu::joinPath("a", "b") == "a/b" && fu::joinPath("a/", "b") == "a/b");
}

int main() {
    testDynArray();
    testLinkedList();
    testHashTable();
    testStack();
    testMergeSort();
    testLCS();
    testFileUtils();
    std::cout << passed << " checks passed, " << failed << " failed\n";
    return failed == 0 ? 0 : 1;
}
