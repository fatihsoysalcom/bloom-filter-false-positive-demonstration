import math
import hashlib
import random
import sys

class BloomFilter:
    def __init__(self, capacity, false_positive_probability):
        # Expected number of items to be added
        self.capacity = capacity
        # Desired false positive probability (p)
        self.false_positive_probability = false_positive_probability

        # Calculate optimal bit array size (m)
        # Formula: m = -(n * ln(p)) / (ln(2)^2)
        self.m = self._get_bit_array_size(capacity, false_positive_probability)
        if self.m < 1: # Ensure minimum size
            self.m = 1

        # Calculate optimal number of hash functions (k)
        # Formula: k = (m / n) * ln(2)
        self.k = self._get_num_hash_functions(capacity, self.m)
        if self.k < 1: # Ensure minimum hash functions
            self.k = 1

        # Initialize the bit array with all zeros
        self.bit_array = [0] * self.m
        self.num_elements = 0

        print(f"Bloom Filter initialized:")
        print(f"  Capacity (n): {self.capacity}")
        print(f"  False Positive Probability (p): {self.false_positive_probability}")
        print(f"  Calculated Bit Array Size (m): {self.m}")
        print(f"  Calculated Number of Hash Functions (k): {self.k}\n")

    def _get_bit_array_size(self, n, p):
        """Calculates the optimal size of the bit array (m)."""
        return int(-(n * math.log(p)) / (math.log(2)**2))

    def _get_num_hash_functions(self, n, m):
        """Calculates the optimal number of hash functions (k)."""
        return int((m / n) * math.log(2))

    def _hash(self, item, seed):
        """Generates a hash value for an item using SHA256 and a seed.
        This simulates multiple independent hash functions."""
        item_bytes = str(item).encode('utf-8')
        # Combine item and seed to produce different hash outputs for each 'k'
        hasher = hashlib.sha256()
        hasher.update(item_bytes + str(seed).encode('utf-8'))
        return int(hasher.hexdigest(), 16)

    def add(self, item):
        """Adds an item to the Bloom filter by setting k bits."""
        if self.num_elements >= self.capacity:
            # Warning: Adding more elements than capacity increases false positive rate.
            pass 

        for i in range(self.k):
            index = self._hash(item, i) % self.m
            self.bit_array[index] = 1 # Set the bit at the calculated index
        self.num_elements += 1

    def contains(self, item):
        """Checks if an item is 'probably present' in the Bloom filter.
        Returns True if all k bits are set, False otherwise."""
        for i in range(self.k):
            index = self._hash(item, i) % self.m
            if self.bit_array[index] == 0:
                # If any of the bits are zero, the item was definitely not added.
                return False
        # If all bits are set, the item is 'probably present'.
        # This is the scenario where false positives can occur.
        return True

# --- Demonstration --- 
if __name__ == "__main__":
    # Define parameters for the Bloom filter
    N_ITEMS_TO_ADD = 1000
    FALSE_POSITIVE_PROBABILITY = 0.01 # Target 1% false positive rate

    # Create a Bloom Filter instance
    bloom = BloomFilter(N_ITEMS_TO_ADD, FALSE_POSITIVE_PROBABILITY)

    # --- Step 1: Add items to the Bloom filter ---
    print("--- Step 1: Adding items ---")
    words_to_add = [f"word_{i}" for i in range(N_ITEMS_TO_ADD)]
    for word in words_to_add:
        bloom.add(word)
    print(f"{len(words_to_add)} words added to the Bloom filter.\n")

    # --- Step 2: Check for items known to be in the filter ---
    print("--- Step 2: Checking for known existing items ---")
    found_count = 0
    for word in words_to_add[:10]: # Check a few of the added words
        if bloom.contains(word):
            found_count += 1
            # print(f"'{word}' is probably present (CORRECT POSITIVE)")
        else:
            print(f"ERROR: '{word}' is not found (should be present! This indicates a bug or extreme hash collision)")
    print(f"Checked {len(words_to_add[:10])} existing words, {found_count} found.\n")

    # --- Step 3: Observe False Positives ---
    # Generate a large number of words that are definitely NOT in the filter
    print("--- Step 3: Observing False Positives ---")
    non_existent_words = [f"non_existent_word_{i}" for i in range(N_ITEMS_TO_ADD, N_ITEMS_TO_ADD + 5000)]
    false_positives = 0
    total_checks = 0

    print(f"Checking {len(non_existent_words)} non-existent words for false positives...")
    for word in non_existent_words:
        total_checks += 1
        if bloom.contains(word):
            false_positives += 1
            # This is a false positive: the item was never added, but the filter says it might be.
            # The article specifically discusses observing this phenomenon.
            # print(f"  '{word}' is probably present (FALSE POSITIVE!)") # Uncomment to see individual FPs

    fp_rate = (false_positives / total_checks) * 100 if total_checks > 0 else 0
    print(f"\nTotal checks for non-existent words: {total_checks}")
    print(f"False positives observed: {false_positives}")
    print(f"Observed False Positive Rate: {fp_rate:.2f}%")
    print(f"Expected False Positive Rate (approx): {FALSE_POSITIVE_PROBABILITY * 100:.2f}%\n")

    # --- Step 4: Demonstrate a definite non-existent item (Correct Negative) ---
    print("--- Step 4: Demonstrating a definite non-existent item ---")
    never_added_word = "definitely_not_here_12345"
    if not bloom.contains(never_added_word):
        print(f"'{never_added_word}' is definitely not present (CORRECT NEGATIVE)")
    else:
        print(f"'{never_added_word}' is probably present (UNEXPECTED FALSE POSITIVE for a single check)")
