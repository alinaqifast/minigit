// LCS.h - line-by-line diff using the Longest Common Subsequence (dynamic programming).
//
// How it works, in three steps:
//   1. Fill a table where cell [i][j] = LCS length of the first i lines of `a`
//      and the first j lines of `b`.
//   2. Walk back from the bottom-right cell to the top-left, choosing at each
//      cell whether the line is Common, Added or Removed (this yields the
//      edit script in reverse).
//   3. Reverse that script into file order and count the additions/removals.
#ifndef LCS_H
#define LCS_H

#include <cstddef>
#include <string>

#include "DynArray.h"

enum class DiffOp { Common, Removed, Added };

struct DiffLine {
    DiffOp op;
    std::string text;
};

struct DiffResult {
    DynArray<DiffLine> lines;  // full edit script, in file order
    std::size_t lcsLength = 0;
    std::size_t added = 0;
    std::size_t removed = 0;
};

namespace lcs_detail {

using Lines = DynArray<std::string>;
using LcsTable = DynArray<DynArray<std::size_t>>;  // (n + 1) rows x (m + 1) columns

// Step 1: build the DP table. Row 0 and column 0 stay 0, because an empty
// prefix shares nothing with any other prefix.
inline LcsTable buildLcsTable(const Lines& a, const Lines& b) {
    const std::size_t n = a.size(), m = b.size();

    LcsTable t;
    t.assign(n + 1, DynArray<std::size_t>());
    for (std::size_t i = 0; i <= n; ++i) t[i].assign(m + 1, 0);

    for (std::size_t i = 1; i <= n; ++i) {
        for (std::size_t j = 1; j <= m; ++j) {
            if (a[i - 1] == b[j - 1]) {
                // Matching last lines extend the best result for both shorter prefixes.
                t[i][j] = t[i - 1][j - 1] + 1;
            } else {
                // Otherwise the best result drops the last line of a or of b.
                const std::size_t dropFromA = t[i - 1][j];
                const std::size_t dropFromB = t[i][j - 1];
                t[i][j] = dropFromA > dropFromB ? dropFromA : dropFromB;
            }
        }
    }
    return t;
}

// Step 2: walk back from (n, m) to (0, 0). Tie-break rules, in priority order:
//   - equal last lines       -> Common (take the diagonal),
//   - Added is allowed       -> when b still has lines and either a is used up
//                               or dropping b's line loses nothing (left >= up),
//   - otherwise              -> Removed.
// The script is produced last-line-first, so it is returned reversed.
inline DynArray<DiffLine> backtraceReversed(const Lines& a, const Lines& b, const LcsTable& t) {
    DynArray<DiffLine> reversed;
    std::size_t i = a.size(), j = b.size();

    while (i > 0 || j > 0) {
        if (i > 0 && j > 0 && a[i - 1] == b[j - 1]) {
            reversed.push_back(DiffLine{DiffOp::Common, a[i - 1]});
            --i;
            --j;
        } else if (j > 0 && (i == 0 || t[i][j - 1] >= t[i - 1][j])) {
            reversed.push_back(DiffLine{DiffOp::Added, b[j - 1]});
            --j;
        } else {
            reversed.push_back(DiffLine{DiffOp::Removed, a[i - 1]});
            --i;
        }
    }
    return reversed;
}

// Step 3: put the script into file order and tally the changes.
inline void appendInFileOrder(const DynArray<DiffLine>& reversed, DiffResult& result) {
    for (std::size_t k = reversed.size(); k > 0; --k) {
        const DiffLine& line = reversed[k - 1];
        if (line.op == DiffOp::Added) ++result.added;
        if (line.op == DiffOp::Removed) ++result.removed;
        result.lines.push_back(line);
    }
}

}  // namespace lcs_detail

// a = old version, b = new version. O(n*m) time and space.
inline DiffResult diffLines(const DynArray<std::string>& a, const DynArray<std::string>& b) {
    const lcs_detail::LcsTable t = lcs_detail::buildLcsTable(a, b);

    DiffResult result;
    result.lcsLength = t[a.size()][b.size()];
    lcs_detail::appendInFileOrder(lcs_detail::backtraceReversed(a, b, t), result);
    return result;
}

#endif
