// HashTable.h - hash table with separate chaining, string keys.
// MiniGit uses it to map a commit ID to its commit record.
#ifndef HASHTABLE_H
#define HASHTABLE_H

#include <cstddef>
#include <string>

#include "DynArray.h"

template <typename V>
class HashTable {
public:
    explicit HashTable(std::size_t initialCapacity = 8)
        : buckets_(nullptr), cap_(initialCapacity < 2 ? 2 : initialCapacity),
          size_(0), lastSteps_(0) {
        buckets_ = new Entry*[cap_]();  // () zero-initialises every bucket to nullptr
    }
    HashTable(const HashTable&) = delete;
    HashTable& operator=(const HashTable&) = delete;
    ~HashTable() {
        for (std::size_t i = 0; i < cap_; ++i) freeChain(buckets_[i]);
        delete[] buckets_;
    }

    // Insert a new key, or overwrite the value if the key exists. Average O(1).
    void insert(const std::string& key, const V& value) {
        std::size_t idx = hashKey(key) % cap_;
        for (Entry* e = buckets_[idx]; e != nullptr; e = e->next) {
            if (e->key == key) { e->value = value; return; }
        }
        buckets_[idx] = new Entry{key, value, buckets_[idx]};  // new head of the chain
        ++size_;
        if (size_ * 4 > cap_ * 3) rehash(cap_ * 2);  // keep load factor <= 0.75
    }

    // Average O(1). Returns nullptr when the key is absent.
    V* find(const std::string& key) {
        std::size_t idx = hashKey(key) % cap_;
        lastSteps_ = 0;
        for (Entry* e = buckets_[idx]; e != nullptr; e = e->next) {
            ++lastSteps_;
            if (e->key == key) return &e->value;
        }
        return nullptr;
    }

    std::size_t size() const { return size_; }
    std::size_t capacity() const { return cap_; }
    std::size_t lastSteps() const { return lastSteps_; }  // chain nodes examined by last find()

    // Used by the "debug hash" command to show the bucket layout.
    void keysInBucket(std::size_t i, DynArray<std::string>& out) const {
        out.clear();
        for (Entry* e = buckets_[i]; e != nullptr; e = e->next) out.push_back(e->key);
    }

private:
    struct Entry {
        std::string key;
        V value;
        Entry* next;
    };

    // djb2 string hash: h = h * 33 + c
    static std::size_t hashKey(const std::string& s) {
        std::size_t h = 5381;
        for (char c : s) h = ((h << 5) + h) + static_cast<unsigned char>(c);
        return h;
    }

    static void freeChain(Entry* e) {
        while (e != nullptr) {
            Entry* next = e->next;
            delete e;
            e = next;
        }
    }

    // Move every existing entry into a bigger bucket array. O(n).
    void rehash(std::size_t newCap) {
        Entry** fresh = new Entry*[newCap]();
        for (std::size_t i = 0; i < cap_; ++i) {
            Entry* e = buckets_[i];
            while (e != nullptr) {
                Entry* next = e->next;
                std::size_t idx = hashKey(e->key) % newCap;
                e->next = fresh[idx];
                fresh[idx] = e;
                e = next;
            }
        }
        delete[] buckets_;
        buckets_ = fresh;
        cap_ = newCap;
    }

    Entry** buckets_;
    std::size_t cap_;
    std::size_t size_;
    std::size_t lastSteps_;
};

#endif
