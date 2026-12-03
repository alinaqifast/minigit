// DynArray.h - a hand-written growable array (our own tiny std::vector).
#ifndef DYNARRAY_H
#define DYNARRAY_H

#include <cstddef>
#include <stdexcept>
#include <utility>

template <typename T>
class DynArray {
public:
    DynArray() : data_(nullptr), size_(0), cap_(0) {}

    DynArray(const DynArray& other) : data_(nullptr), size_(0), cap_(0) {
        reserve(other.size_);
        for (std::size_t i = 0; i < other.size_; ++i) data_[i] = other.data_[i];
        size_ = other.size_;
    }

    DynArray(DynArray&& other) noexcept
        : data_(other.data_), size_(other.size_), cap_(other.cap_) {
        other.data_ = nullptr;
        other.size_ = 0;
        other.cap_ = 0;
    }

    DynArray& operator=(DynArray other) noexcept {  // copy-and-swap
        std::swap(data_, other.data_);
        std::swap(size_, other.size_);
        std::swap(cap_, other.cap_);
        return *this;
    }

    ~DynArray() { delete[] data_; }

    void push_back(const T& value) {
        T copy = value;  // value might live inside this array; copy before growing
        if (size_ == cap_) reserve(cap_ == 0 ? 4 : cap_ * 2);
        data_[size_++] = std::move(copy);
    }

    void reserve(std::size_t newCap) {
        if (newCap <= cap_) return;
        T* fresh = new T[newCap];
        for (std::size_t i = 0; i < size_; ++i) fresh[i] = std::move(data_[i]);
        delete[] data_;
        data_ = fresh;
        cap_ = newCap;
    }

    void assign(std::size_t count, const T& value) {
        clear();
        reserve(count);
        for (std::size_t i = 0; i < count; ++i) data_[i] = value;
        size_ = count;
    }

    void clear() { size_ = 0; }

    T& operator[](std::size_t i) {
        if (i >= size_) throw std::out_of_range("DynArray index out of range");
        return data_[i];
    }
    const T& operator[](std::size_t i) const {
        if (i >= size_) throw std::out_of_range("DynArray index out of range");
        return data_[i];
    }

    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }

private:
    T* data_;
    std::size_t size_;
    std::size_t cap_;
};

#endif
