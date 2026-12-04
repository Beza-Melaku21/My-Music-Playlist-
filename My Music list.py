class Song:
    def __init__(self, song_id, title, artist, album, duration):
        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.album = album
        self.duration = duration

    def to_dict_like(self):
        return (
            f"[{self.song_id}] {self.title} - {self.artist} "
            f"({self.album}, {self.duration}s)"
        )

    def __str__(self):
        return self.to_dict_like()


class _SongNode:
    def __init__(self, song, next_node=None, prev_node=None):
        self.song = song
        self.next = next_node
        self.prev = prev_node


class _SearchResultNode:
    def __init__(self, song, next_node=None):
        self.song = song
        self.next = next_node


class SearchMatches:
    def __init__(self):
        self.head = None
        self.tail = None
        self.count = 0

    def add(self, song):
        node = _SearchResultNode(song)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.count += 1

    def __str__(self):
        if self.head is None:
            return "No matching songs found."
        out = ""
        curr = self.head
        idx = 1
        while curr is not None:
            out += f"  {idx}. {curr.song}\n"
            curr = curr.next
            idx += 1
        return out.rstrip()


def _valid_song(song):
    if song is None or not isinstance(song, Song):
        return False, "Invalid song object."
    if song.song_id is None or song.song_id == "":
        return False, "Song ID cannot be empty."
    if not isinstance(song.song_id, (int, str)) or isinstance(song.song_id, bool):
        return False, "Song ID must be an integer or string."
    if not isinstance(song.title, str) or not song.title.strip():
        return False, "Song title is required."
    if not isinstance(song.artist, str) or not song.artist.strip():
        return False, "Artist is required."
    if not isinstance(song.album, str) or not song.album.strip():
        return False, "Album is required."
    if not isinstance(song.duration, int) or isinstance(song.duration, bool) or song.duration <= 0:
        return False, "Duration must be a positive integer (in seconds)."
    return True, ""

# 1. Singly Linked Playlist

class SinglyPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def _has_duplicate_id(self, song_id):
        curr = self.head
        while curr is not None:
            if curr.song.song_id == song_id:
                return True
            curr = curr.next
        return False

    def add_song(self, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def insert_song(self, position, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if not isinstance(position, int) or isinstance(position, bool) or position < 0 or position > self.size:
            print(f"Position {position} is out of range (0 to {self.size}).")
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            self.size = 1
            return True

        if position == 0:
            new_node.next = self.head
            self.head = new_node
            self.size += 1
            return True

        if position == self.size:
            self.tail.next = new_node
            self.tail = new_node
            self.size += 1
            return True

        prev = self.head
        steps = 0
        while steps < position - 1:
            prev = prev.next
            steps += 1

        new_node.next = prev.next
        prev.next = new_node
        self.size += 1
        return True

    def remove_song(self, song_id):
        if self.head is None:
            print("Playlist is empty. Nothing to remove.")
            return False

        prev = None
        curr = self.head
        while curr is not None and curr.song.song_id != song_id:
            prev = curr
            curr = curr.next

        if curr is None:
            print(f"Song with ID '{song_id}' not found.")
            return False

        next_selection = self.current
        if self.current is curr:
            if curr.next is not None:
                next_selection = curr.next
            elif prev is not None:
                next_selection = prev
            else:
                next_selection = None

        if prev is None:
            self.head = curr.next
            if self.head is None:
                self.tail = None
        else:
            prev.next = curr.next
            if curr is self.tail:
                self.tail = prev

        curr.next = None
        self.size -= 1
        self.current = next_selection if self.size > 0 else None
        return True

    def search_song(self, title):
        matches = SearchMatches()
        if not isinstance(title, str):
            return matches
        target = title.strip().lower()
        curr = self.head
        while curr is not None:
            if curr.song.title.lower() == target:
                matches.add(curr.song)
            curr = curr.next
        return matches

    def current_song(self):
        if self.current is None:
            return None
        return self.current.song

    def next_song(self):
        if self.current is None:
            print("Playlist is empty.")
            return None
        if self.current.next is None:
            print("Already at the end of the playlist.")
            return self.current.song
        self.current = self.current.next
        return self.current.song

    def display_playlist(self):
        if self.head is None:
            print("[Singly Playlist is empty]")
            return
        print("--- Singly Linked Playlist ---")
        curr = self.head
        i = 1
        while curr is not None:
            marker = " <-- current" if curr is self.current else ""
            print(f"{i}. {curr.song}{marker}")
            curr = curr.next
            i += 1

    def total_duration(self):
        total = 0
        curr = self.head
        while curr is not None:
            total += curr.song.duration
            curr = curr.next
        return total

    def reverse_playlist(self):
        if self.head is None or self.head is self.tail:
            return

        prev = None
        curr = self.head
        self.tail = self.head

        while curr is not None:
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt

        self.head = prev # self.current still points to the same node object

# 2. Doubly Linked Playlist


class DoublyPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def _has_duplicate_id(self, song_id):
        curr = self.head
        while curr is not None:
            if curr.song.song_id == song_id:
                return True
            curr = curr.next
        return False

    def add_song(self, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def insert_song(self, position, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if not isinstance(position, int) or isinstance(position, bool) or position < 0 or position > self.size:
            print(f"Position {position} is out of range (0 to {self.size}).")
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            self.size = 1
            return True

        if position == 0:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
            self.size += 1
            return True

        if position == self.size:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
            self.size += 1
            return True

        curr = self.head
        idx = 0
        while idx < position:
            curr = curr.next
            idx += 1

        before = curr.prev
        before.next = new_node
        new_node.prev = before
        new_node.next = curr
        curr.prev = new_node
        self.size += 1
        return True

    def remove_song(self, song_id):
        if self.head is None:
            print("Playlist is empty. Nothing to remove.")
            return False

        curr = self.head
        while curr is not None and curr.song.song_id != song_id:
            curr = curr.next

        if curr is None:
            print(f"Song with ID '{song_id}' not found.")
            return False

        next_selection = self.current
        if self.current is curr:
            if curr.next is not None:
                next_selection = curr.next
            elif curr.prev is not None:
                next_selection = curr.prev
            else:
                next_selection = None

        if curr.prev is not None:
            curr.prev.next = curr.next
        else:
            self.head = curr.next

        if curr.next is not None:
            curr.next.prev = curr.prev
        else:
            self.tail = curr.prev

        curr.next = None
        curr.prev = None
        self.size -= 1
        self.current = next_selection if self.size > 0 else None
        return True

    def search_song(self, title):
        matches = SearchMatches()
        if not isinstance(title, str):
            return matches
        target = title.strip().lower()
        curr = self.head
        while curr is not None:
            if curr.song.title.lower() == target:
                matches.add(curr.song)
            curr = curr.next
        return matches

    def current_song(self):
        if self.current is None:
            return None
        return self.current.song

    def next_song(self):
        if self.current is None:
            print("Playlist is empty.")
            return None
        if self.current.next is None:
            print("Already at the end of the playlist.")
            return self.current.song
        self.current = self.current.next
        return self.current.song

    def previous_song(self):
        if self.current is None:
            print("Playlist is empty.")
            return None
        if self.current.prev is None:
            print("Already at the start of the playlist.")
            return self.current.song
        self.current = self.current.prev
        return self.current.song

    def display_playlist(self):
        if self.head is None:
            print("[Doubly Playlist is empty]")
            return
        print("--- Doubly Linked Playlist ---")
        curr = self.head
        i = 1
        while curr is not None:
            marker = " <-- current" if curr is self.current else ""
            print(f"{i}. {curr.song}{marker}")
            curr = curr.next
            i += 1

    def total_duration(self):
        total = 0
        curr = self.head
        while curr is not None:
            total += curr.song.duration
            curr = curr.next
        return total

    def reverse_playlist(self):
        if self.head is None or self.head is self.tail:
            return

        curr = self.head
        while curr is not None:
            temp_next = curr.next
            curr.next = curr.prev
            curr.prev = temp_next
            curr = temp_next

        old_head = self.head
        self.head = self.tail
        self.tail = old_head

# 3. Circular Singly Linked Playlist

class CircularSinglyPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def _has_duplicate_id(self, song_id):
        if self.head is None:
            return False
        curr = self.head
        while True:
            if curr.song.song_id == song_id:
                return True
            curr = curr.next
            if curr is self.head:
                break
        return False

    def add_song(self, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            new_node.next = new_node
        else:
            new_node.next = self.head
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def insert_song(self, position, song):
        ok, msg = _valid_song(song)
        if not ok:
            print(msg)
            return False
        if not isinstance(position, int) or isinstance(position, bool) or position < 0 or position > self.size:
            print(f"Position {position} is out of range (0 to {self.size}).")
            return False
        if self._has_duplicate_id(song.song_id):
            print(f"Duplicate song ID '{song.song_id}' rejected.")
            return False

        new_node = _SongNode(song)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            new_node.next = new_node
            self.size = 1
            return True

        if position == 0:
            new_node.next = self.head
            self.head = new_node
            self.tail.next = self.head
            self.size += 1
            return True

        if position == self.size:
            new_node.next = self.head
            self.tail.next = new_node
            self.tail = new_node
            self.size += 1
            return True

        prev = self.head
        steps = 0
        while steps < position - 1:
            prev = prev.next
            steps += 1

        new_node.next = prev.next
        prev.next = new_node
        self.size += 1
        return True

    def remove_song(self, song_id):
        if self.head is None:
            print("Playlist is empty. Nothing to remove.")
            return False

        prev = self.tail
        curr = self.head
        found = False

        while True:
            if curr.song.song_id == song_id:
                found = True
                break
            prev = curr
            curr = curr.next
            if curr is self.head:
                break

        if not found:
            print(f"Song with ID '{song_id}' not found.")
            return False

        if self.size == 1:
            self.head = None
            self.tail = None
            self.current = None
            self.size = 0
            curr.next = None
            return True

        circular_next = curr.next
        prev.next = curr.next

        if curr is self.head:
            self.head = curr.next
        if curr is self.tail:
            self.tail = prev

        if self.current is curr:
            self.current = circular_next

        curr.next = None
        self.size -= 1
        return True

    def search_song(self, title):
        matches = SearchMatches()
        if self.head is None or not isinstance(title, str):
            return matches
        target = title.strip().lower()
        curr = self.head
        while True:
            if curr.song.title.lower() == target:
                matches.add(curr.song)
            curr = curr.next
            if curr is self.head:
                break
        return matches

    def current_song(self):
        if self.current is None:
            return None
        return self.current.song

    def next_song(self):
        if self.current is None:
            print("Playlist is empty.")
            return None
        self.current = self.current.next
        return self.current.song

    def display_playlist(self):
        if self.head is None:
            print("[Circular Playlist is empty]")
            return
        print("--- Circular Singly Linked Playlist ---")
        curr = self.head
        i = 1
        while True:
            marker = " <-- current" if curr is self.current else ""
            print(f"{i}. {curr.song}{marker}")
            curr = curr.next
            i += 1
            if curr is self.head:
                break

    def total_duration(self):
        if self.head is None:
            return 0
        total = 0
        curr = self.head
        while True:
            total += curr.song.duration
            curr = curr.next
            if curr is self.head:
                break
        return total

    def reverse_playlist(self):
        if self.head is None or self.size == 1:
            return

        old_head = self.head
        prev = self.tail
        curr = self.head

        while True:
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt
            if curr is self.head:
                break

        self.head = prev
        self.tail = old_head
        self.tail.next = self.head

# Example Demonstration

if __name__ == "__main__":
    sA = Song("S1", "Song A", "Artist 1", "Album 1", 180)
    sB = Song("S2", "Song B", "Artist 2", "Album 2", 240)
    sC = Song("S3", "Song C", "Artist 3", "Album 3", 200)

    print(" Singly ")
    sp = SinglyPlaylist()
    sp.add_song(Song("S1", "Song A", "Artist 1", "Album 1", 180))
    sp.add_song(Song("S2", "Song B", "Artist 2", "Album 2", 240))
    sp.add_song(Song("S3", "Song C", "Artist 3", "Album 3", 200))
    print("Total duration:", sp.total_duration())  # 620
    sp.next_song()  
    sp.next_song()  
    sp.next_song()  
    print("Current:", sp.current_song())
    sp.reverse_playlist()
    sp.display_playlist()

    print("\n Doubly ")
    dp = DoublyPlaylist()
    dp.add_song(Song("S1", "Song A", "Artist 1", "Album 1", 180))
    dp.add_song(Song("S2", "Song B", "Artist 2", "Album 2", 240))
    dp.add_song(Song("S3", "Song C", "Artist 3", "Album 3", 200))
    dp.next_song()      
    dp.next_song()      
    dp.previous_song()  
    print("Current:", dp.current_song())

    print("\n Circular ")
    cp = CircularSinglyPlaylist()
    cp.add_song(Song("S1", "Song A", "Artist 1", "Album 1", 180))
    cp.add_song(Song("S2", "Song B", "Artist 2", "Album 2", 240))
    cp.add_song(Song("S3", "Song C", "Artist 3", "Album 3", 200))
    cp.next_song()  
    cp.next_song()  
    cp.next_song()  
    print("Current after wrap:", cp.current_song())
    cp.next_song()  
    cp.remove_song("S2")  
    print("Total after delete:", cp.total_duration())  
    cp.reverse_playlist() 
    cp.display_playlist()


