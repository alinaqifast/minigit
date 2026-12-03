// Stack.h - LIFO stack built from linked nodes.
// MiniGit uses it to remember working-file states for "rollback".
#ifndef STACK_H
#define STACK_H

#include <cstddef>

template <typename T>
class Stack {
public:
    Stack() : top_(nullptr), size_(0) {}
    Stack(const Stack&) = delete;
    Stack& operator=(const Stack&) = delete;
    ~Stack() { clear(); }

    void push(const T& value) {  // O(1)
        top_ = new Node{value, top_};
        ++size_;
    }

    bool pop(T& out) {  // O(1). Returns false if the stack is empty.
        if (top_ == nullptr) return false;
        Node* old = top_;
        out = old->value;
        top_ = old->next;
        delete old;
        --size_;
        return true;
    }

    const T* peek() const { return top_ ? &top_->value : nullptr; }  // O(1)

    // depthFromTop 0 = top element. O(depth); used only by the debug command.
    const T* at(std::size_t depthFromTop) const {
        Node* cur = top_;
        while (cur != nullptr && depthFromTop > 0) {
            cur = cur->next;
            --depthFromTop;
        }
        return cur ? &cur->value : nullptr;
    }

    bool empty() const { return top_ == nullptr; }
    std::size_t size() const { return size_; }

    void clear() {
        T discard;
        while (pop(discard)) {}
    }

private:
    struct Node {
        T value;
        Node* next;
    };
    Node* top_;
    std::size_t size_;
};

#endif
