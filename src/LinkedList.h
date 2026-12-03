// LinkedList.h - singly linked list. MiniGit uses it to store commits,
// newest at the head (insert at head is O(1)).
#ifndef LINKEDLIST_H
#define LINKEDLIST_H

#include <cstddef>

template <typename T>
class SinglyLinkedList {
public:
    struct Node {
        T value;
        Node* next;
        Node(const T& v, Node* n) : value(v), next(n) {}
    };

    SinglyLinkedList() : head_(nullptr), size_(0) {}
    SinglyLinkedList(const SinglyLinkedList&) = delete;
    SinglyLinkedList& operator=(const SinglyLinkedList&) = delete;
    ~SinglyLinkedList() { clear(); }

    // O(1). Returns a pointer to the stored value; it stays valid until clear().
    T* pushFront(const T& value) {
        head_ = new Node(value, head_);
        ++size_;
        return &head_->value;
    }

    // O(n) linear search by traversal.
    template <typename Pred>
    T* findIf(Pred pred) const {
        for (Node* cur = head_; cur != nullptr; cur = cur->next)
            if (pred(cur->value)) return &cur->value;
        return nullptr;
    }

    Node* head() const { return head_; }
    std::size_t size() const { return size_; }

    void clear() {
        while (head_ != nullptr) {
            Node* next = head_->next;
            delete head_;
            head_ = next;
        }
        size_ = 0;
    }

private:
    Node* head_;
    std::size_t size_;
};

#endif
