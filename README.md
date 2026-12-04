# Music Playlist Engine (Linked Lists)

A Python implementation of a music playlist management engine built from scratch using **singly linked**, **doubly linked**, and **circular singly linked** lists. 

This project focuses on manual pointer manipulation and reference integrity without relying on Python's built-in collections (`list`, `dict`, `set`, or `deque`) to store, index, or navigate the playlist.

## What's Inside

Everything is kept clean and self-contained inside `playlist_engine.py`:

* **`Song` & Node Models:** Stores song metadata (`song_id`, `title`, `artist`, `album`, and `duration` in seconds) along with `_SongNode` pointers (`next` and `prev`) and a lightweight `SearchMatches` linked structure for search results.
* **`SinglyPlaylist`:** Forward-only traversal where the last node points to `None`.
* **`DoublyPlaylist`:** Bidirectional traversal supporting both `next_song()` and `previous_song()`.
* **`CircularSinglyPlaylist`:** Closed-loop structure where `tail.next` always points back to `head` when non-empty.
* **Demo & Edge-Case Tests:** Running the file directly walks through the sample scenario (Songs A, B, and C) and verifies boundary behavior.

## Requirements

* **Python 3.8+**
* Uses only standard Python syntax—no third-party libraries or external packages are needed.

## How to Run

1. Open a terminal or command prompt in the project folder.
2. Run the main script:

```bash
python playlist_engine.py
```

### Expected Output
When executed, the script runs through three demonstrations:
1. **Singly Linked Playlist:** Appends Songs A (180s), B (240s), and C (200s), verifies the 620s total duration, steps forward to C, handles the end-of-list boundary without crashing, and reverses the playlist in place.
2. **Doubly Linked Playlist:** Navigates forward from A to C and steps backward to B using `previous_song()`.
3. **Circular Singly Linked Playlist:** Wraps around from C back to A, deletes the currently selected song (B) while automatically advancing selection to C (updating duration to 380s), and reverses the remaining nodes (`C -> A`) while keeping C selected.

## Supported Operations

All three playlist classes share the same core interface:

| Method | Description |
| :--- | :--- |
| `add_song(song)` | Appends a song to the end of the playlist. Rejects duplicate IDs and invalid durations. |
| `insert_song(position, song)` | Inserts a song at a zero-based index (`0` to `size`). Preserves the currently selected song. |
| `remove_song(song_id)` | Deletes the song matching `song_id`. If the active song is removed, selects its successor (or predecessor if at the end). |
| `search_song(title)` | Performs a case-insensitive search and returns all matching songs. |
| `current_song()` | Returns the currently selected `Song` object, or `None` if the playlist is empty. |
| `next_song()` | Advances `current` to the next track (wraps to `head` in circular mode; reports boundary at `tail` in linear modes). |
| `previous_song()` | Moves `current` backward *(implemented for `DoublyPlaylist`)*. |
| `display_playlist()` | Traverses the linked nodes from `head` and prints each track, marking the active song. |
| `total_duration()` | Sums and returns the total playback length in seconds. |
| `reverse_playlist()` | Reverses the playlist order in place by rewiring node pointers without swapping song records. |

## Edge Cases Handled

* **Empty & Single-Node Lists:** Ensures `head`, `tail`, and `current` are all `None` when empty, initialized together on the first insertion, and reset cleanly if the last remaining song is deleted.
* **Boundary Protection:** Attempting to move past `tail` or before `head` in linear playlists leaves `current` unchanged and prints a clear message instead of raising an `AttributeError`.
* **Circular Loop Safety:** Traversals (`display_playlist`, `total_duration`, `search_song`) explicitly check when the pointer returns to `head` so they never get stuck in an infinite loop.
* **Input Validation:** Rejects duplicate song IDs, non-positive durations, and out-of-bounds insertion indices without corrupting existing pointers.
