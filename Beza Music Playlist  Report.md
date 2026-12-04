# Music Playlist Engine Using Linked Lists

## 1. Design Overview and Data Model

The goal of this project is to build the core navigation and editing logic of a music playlist without relying on Python's built-in dynamic arrays (`list`), hash maps (`dict`), or `collections.deque`. Every playlist stores `Song` objects containing five fields: a unique `song_id` (integer or string), `title`, `artist`, `album`, and `duration` in positive seconds.

Each node (`_SongNode`) wraps a single `Song` record along with a `next` pointer (and a `prev` pointer in the doubly linked version). Every playlist class maintains three primary references—`head`, `tail`, and `current`—plus an integer `size` counter. Keeping a direct `tail` reference allows appending at the end in constant time instead of scanning the entire chain on every `add_song` call. To satisfy the restriction against built-in collections inside the engine, `search_song` returns matches inside a lightweight linked container (`SearchMatches`).

## 2. Pointer Structure and Link Invariants

Maintaining reference integrity across insertions, deletions, and in-place reversals requires enforcing strict boundary invariants for each variant:

```
1. Singly Linked Playlist (Linear, Forward-Only)
   head                              current                 tail
    |                                   |                     |
    v                                   v                     v
[ Song A | next ] ---> [ Song B | next ] ---> [ Song C | None ]

2. Doubly Linked Playlist (Linear, Bidirectional)
   head                                       current / tail
    |                                               |
    v                                               v
[ None | A | next ] <---> [ prev | B | next ] <---> [ prev | C | None ]

3. Circular Singly Linked Playlist (Closed Loop)
   head / current                                    tail
    |                                                 |
    v                                                 v
+-> [ Song A | next ] ---> [ Song B | next ] ---> [ Song C | next ] -+
|                                                                    |
+--------------------------------------------------------------------+

```

* **Empty State:** When `size == 0`, `head`, `tail`, and `current` are all `None`. Inserting the first song initializes all three pointers to that new node.

* **Selection Preservation:** Subsequent insertions and `reverse_playlist()` rearrange node links without moving `current`, so the active track stays selected even when its position in the order shifts.

* **Deletion Fallback:** If the deleted node is `current`, selection moves to its successor (`curr.next`) when available, otherwise its predecessor. In the circular list, deleting any node in a multi-node list advances `current` to its circular successor (`curr.next`), wrapping from tail back to head.

* **Circular Termination:** Because there is no `None` terminator in the circular variant, traversals (`display_playlist`, `total_duration`, `search_song`) use a loop that stops as soon as the walker returns to `self.head`.

## 3. Complexity Analysis

The table below compares worst-case time complexity and auxiliary space complexity (extra memory allocated during the operation, excluding the existing playlist nodes) across all three variants for a playlist of $n$ songs.

| Operation | Singly Linked | Doubly Linked | Circular Singly | Aux. Space & Notes | 
| ----- | ----- | ----- | ----- | ----- | 
| `add_song(song)` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. Link update is $O(1)$ via `tail`, but duplicate-ID scan checks all $n$ nodes. | 
| `insert_song(pos, s)` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. $O(n)$ to check duplicate ID and walk to `pos - 1`; head/tail relink is $O(1)$. | 
| `remove_song(id)` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. Linear scan by `song_id`; unlinking itself is $O(1)$ once located. | 
| `search_song(title)` | $O(n)$ | $O(n)$ | $O(n)$ | $O(k)$ space for $k$ matching results ($O(n)$ worst case if all titles match). | 
| `current_song()` | $O(1)$ | $O(1)$ | $O(1)$ | $O(1)$ space. Direct field read on `self.current`. | 
| `next_song()` | $O(1)$ | $O(1)$ | $O(1)$ | $O(1)$ space. Single pointer step (`current = current.next`). | 
| `previous_song()` | Not supported ($O(n)$ if scanned) | $O(1)$ | Not supported ($O(n)$ if scanned) | $O(1)$ space in doubly linked list via `current.prev`. | 
| `display_playlist()` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. Visits each node once. | 
| `total_duration()` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. Single accumulator variable across $n$ nodes. | 
| `reverse_playlist()` | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ space. In-place pointer reversal using three temporary references. | 

### Assumptions Behind the Complexity Bounds

* **Maintained References:** Each playlist stores `head`, `tail`, `current`, and `size`. Without `tail`, appending to a singly or circular list would require $O(n)$ traversal even without ID validation.

* **Duplicate-ID Validation:** Because auxiliary hash sets are prohibited by the project rules, checking uniqueness requires scanning existing nodes in $O(n)$ time before every insertion.

* **Output Storage:** Traversal operations that only print or sum durations use $O(1)$ extra memory, whereas `search_song` allocates one result node per match ($O(k)$).

## 4. Memory Overhead and Variant Selection

In Python, every object carries standard object-header overhead plus references to its attributes. Both the singly linked and circular singly linked nodes store two references per node (`song` and `next`), meaning circularity adds zero extra per-node memory—only the invariant that `tail.next` points to `head` instead of `None`. A doubly linked node stores three references (`song`, `next`, and `prev`), adding one extra pointer per song (8 bytes on a 64-bit Python runtime) and requiring two link updates instead of one on every insert, delete, and reversal.

> **Variant Choice for Backward Navigation:** For a music player that supports a "Previous Track" button, the **doubly linked list** is the clear choice. Moving backward takes $O(1)$ time via `current.prev`, and deleting the currently playing tail node falls back to its predecessor in $O(1)$ time without scanning from `head`. In a singly or circular singly linked list, stepping backward requires walking from `head` until reaching the node whose `next` pointer equals `current`—an $O(n)$ operation on every skip-back press. The modest cost of one extra pointer per node is well worth constant-time bidirectional navigation.

## 5. Verification and Test Outcomes

Automated assertion tests were executed across all three playlist classes covering standard operations, boundary conditions, and invalid inputs:

| Test Scenario | Action & Expected Behavior | Result | 
| ----- | ----- | ----- | 
| **Empty & Single-Node State** | Verify `head`, `tail`, and `current` are `None` initially, set on first insert, and cleared back to `None` when the sole song is removed. | Passed (All 3) | 
| **Sequential Append & Duration** | Append Song A (180s), Song B (240s), and Song C (200s); verify order A $\rightarrow$ B $\rightarrow$ C, total duration 620s, and A remains selected. | Passed (All 3) | 
| **Boundary Navigation** | Advance to C: singly/doubly report end and keep C selected; circular wraps to A. Doubly steps back from C to B; at head, `previous_song()` keeps head selected. | Passed (All 3) | 
| **Deletion & In-Place Reversal** | With B selected, remove B $\rightarrow$ order becomes A, C (380s) and C becomes selected. Reverse playlist $\rightarrow$ order becomes C, A and C stays selected. | Passed (All 3) | 
| **Validation & Circular Loop Safety** | Reject duplicate IDs, non-positive durations, and out-of-range positions without mutating state. Confirm circular traversals terminate after visiting $n$ nodes. | Passed (All 3) | 