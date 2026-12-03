// MergeSort.h - stable top-down merge sort for DynArray.
#ifndef MERGESORT_H
#define MERGESORT_H

#include <cstddef>

#include "DynArray.h"

// Sorts the half-open range [lo, hi) of a. tmp is scratch space of the same size.
template <typename T, typename Less>
void mergeSortRange(DynArray<T>& a, DynArray<T>& tmp, std::size_t lo, std::size_t hi, Less less) {
    if (hi - lo < 2) return;  // 0 or 1 element: already sorted
    std::size_t mid = lo + (hi - lo) / 2;
    mergeSortRange(a, tmp, lo, mid, less);   // sort left half
    mergeSortRange(a, tmp, mid, hi, less);   // sort right half

    std::size_t i = lo, j = mid, k = lo;     // merge the two sorted halves
    while (i < mid && j < hi) {
        if (less(a[j], a[i])) tmp[k++] = a[j++];  // take right only if strictly smaller
        else                  tmp[k++] = a[i++];  // ties go left => stable
    }
    while (i < mid) tmp[k++] = a[i++];
    while (j < hi)  tmp[k++] = a[j++];
    for (k = lo; k < hi; ++k) a[k] = tmp[k];
}

// O(n log n) time, O(n) extra space. less(x, y) means "x must come before y".
template <typename T, typename Less>
void mergeSort(DynArray<T>& a, Less less) {
    DynArray<T> tmp;
    tmp.assign(a.size(), T());
    mergeSortRange(a, tmp, 0, a.size(), less);
}

#endif
