class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    """LRU cache: hash map + doubly linked list. get/put are O(1)."""

    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self.map = {}
        self.head, self.tail = _Node(), _Node()  # sentinels: head=MRU side, tail=LRU side
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, n):
        n.prev.next, n.next.prev = n.next, n.prev

    def _add_front(self, n):
        n.next, n.prev = self.head.next, self.head
        self.head.next.prev = n
        self.head.next = n

    def get(self, key):
        n = self.map.get(key)
        if n is None:
            return None
        self._remove(n)
        self._add_front(n)
        return n.value

    def put(self, key, value):
        n = self.map.get(key)
        if n:
            n.value = value
            self._remove(n)
            self._add_front(n)
            return None
        evicted = None
        if len(self.map) >= self.capacity:
            lru = self.tail.prev
            self._remove(lru)
            del self.map[lru.key]
            evicted = lru.key
        n = _Node(key, value)
        self.map[key] = n
        self._add_front(n)
        return evicted

    def items(self):
        """Most recently used first."""
        out, n = [], self.head.next
        while n is not self.tail:
            out.append((n.key, n.value))
            n = n.next
        return out

    def __len__(self):
        return len(self.map)
