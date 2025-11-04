"""
Bitcoin Mining Engine

This module implements the actual mining algorithm - the proof-of-work
computation that attempts to find a valid block hash.

Mining Process:
1. Get a block template (header with all fields except nonce)
2. Start with nonce = 0
3. Hash the block header
4. Check if hash meets difficulty target
5. If yes: valid block found! If no: increment nonce and try again
6. Repeat millions/billions of times until valid hash found
"""

import time
from typing import Optional, Callable
from block import BlockHeader


class Miner:
    """
    Bitcoin proof-of-work mining engine.

    This class performs the actual mining - repeatedly hashing block headers
    with different nonces until a valid hash is found.
    """

    def __init__(self, block_header: BlockHeader):
        """
        Initialize miner with a block template.

        Args:
            block_header: BlockHeader to mine (will modify nonce)
        """
        self.header = block_header
        self.hashes_computed = 0
        self.start_time = 0

    def mine(self, max_nonce: int = 0xffffffff,
             progress_callback: Optional[Callable[[int, float], None]] = None) -> bool:
        """
        Mine a block by finding a valid nonce.

        This is the core mining loop. It will try every nonce from the current
        value up to max_nonce, looking for a hash that meets the target.

        Args:
            max_nonce: Maximum nonce to try (default: 2^32 - 1)
            progress_callback: Optional function to call with progress updates
                              (hashes_per_second, current_nonce)

        Returns:
            True if valid block found, False if exhausted all nonces
        """
        print(f"\n{'='*70}")
        print(f"Starting mining operation...")
        print(f"{'='*70}")
        print(f"Target difficulty: 0x{self.header.bits:08x}")
        print(f"Target value: {self.header.bits_to_target(self.header.bits)}")
        print(f"Previous block: {self.header.prev_block[::-1].hex()}")
        print(f"Merkle root: {self.header.merkle_root[::-1].hex()}")
        print(f"{'='*70}\n")

        self.start_time = time.time()
        self.hashes_computed = 0

        # Track progress
        last_report_time = self.start_time
        report_interval = 5.0  # Report every 5 seconds

        # Try each nonce value
        while self.header.nonce <= max_nonce:
            # Compute hash for current nonce
            block_hash = self.header.hash()
            self.hashes_computed += 1

            # Check if we found a valid block!
            if self.header.meets_target():
                elapsed = time.time() - self.start_time
                hash_rate = self.hashes_computed / elapsed if elapsed > 0 else 0

                print(f"\n{'='*70}")
                print(f"🎉 VALID BLOCK FOUND! 🎉")
                print(f"{'='*70}")
                print(f"Block hash: {self.header.hash_hex()}")
                print(f"Nonce: {self.header.nonce}")
                print(f"Hashes computed: {self.hashes_computed:,}")
                print(f"Time elapsed: {elapsed:.2f} seconds")
                print(f"Hash rate: {hash_rate:,.2f} H/s")
                print(f"{'='*70}\n")

                return True

            # Report progress periodically
            current_time = time.time()
            if current_time - last_report_time >= report_interval:
                elapsed = current_time - self.start_time
                hash_rate = self.hashes_computed / elapsed if elapsed > 0 else 0

                print(f"Mining... Nonce: {self.header.nonce:,} | "
                      f"Hashes: {self.hashes_computed:,} | "
                      f"Rate: {hash_rate:,.2f} H/s | "
                      f"Time: {elapsed:.1f}s")

                if progress_callback:
                    progress_callback(hash_rate, self.header.nonce)

                last_report_time = current_time

            # Try next nonce
            self.header.nonce += 1

        # Exhausted all nonces without finding valid block
        print(f"\nExhausted nonce range without finding valid block")
        return False

    def get_hash_rate(self) -> float:
        """
        Calculate current mining hash rate.

        Returns:
            Hashes per second
        """
        elapsed = time.time() - self.start_time
        if elapsed > 0:
            return self.hashes_computed / elapsed
        return 0.0


class MiningPool:
    """
    Simple mining pool simulator for educational purposes.

    In real mining, you'd connect to a pool that distributes work.
    This simulates that by managing multiple mining attempts with
    different nonce ranges.
    """

    def __init__(self):
        self.total_hashes = 0
        self.blocks_found = 0

    def mine_with_ranges(self, header: BlockHeader,
                        ranges: list[tuple[int, int]]) -> Optional[int]:
        """
        Try mining with different nonce ranges (simulates pool mining).

        Args:
            header: Block header template
            ranges: List of (start_nonce, end_nonce) tuples

        Returns:
            Winning nonce if found, None otherwise
        """
        for start, end in ranges:
            header.nonce = start
            miner = Miner(header)

            print(f"Trying nonce range {start:,} to {end:,}")

            if miner.mine(max_nonce=end):
                self.total_hashes += miner.hashes_computed
                self.blocks_found += 1
                return header.nonce

            self.total_hashes += miner.hashes_computed

        return None


def estimate_time_to_find_block(difficulty_bits: int, hash_rate: float) -> float:
    """
    Estimate how long it will take to find a block at current difficulty.

    This is probabilistic - actual time will vary significantly.

    Args:
        difficulty_bits: Current difficulty target (bits field)
        hash_rate: Mining hash rate (hashes per second)

    Returns:
        Estimated seconds to find a block (on average)
    """
    # Calculate target from bits
    target = BlockHeader.bits_to_target(difficulty_bits)

    # Maximum possible hash value (2^256)
    max_hash = 2 ** 256

    # Probability of success per hash
    probability = target / max_hash

    # Expected number of hashes needed
    expected_hashes = 1 / probability

    # Time in seconds
    if hash_rate > 0:
        return expected_hashes / hash_rate
    return float('inf')


def format_hash_rate(hash_rate: float) -> str:
    """
    Format hash rate in human-readable form.

    Args:
        hash_rate: Hashes per second

    Returns:
        Formatted string (e.g., "1.5 MH/s")
    """
    if hash_rate >= 1e12:
        return f"{hash_rate/1e12:.2f} TH/s"
    elif hash_rate >= 1e9:
        return f"{hash_rate/1e9:.2f} GH/s"
    elif hash_rate >= 1e6:
        return f"{hash_rate/1e6:.2f} MH/s"
    elif hash_rate >= 1e3:
        return f"{hash_rate/1e3:.2f} KH/s"
    else:
        return f"{hash_rate:.2f} H/s"


def format_time(seconds: float) -> str:
    """
    Format time duration in human-readable form.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted string (e.g., "2 hours 34 minutes")
    """
    if seconds >= 365.25 * 24 * 3600:
        years = seconds / (365.25 * 24 * 3600)
        return f"{years:.1f} years"
    elif seconds >= 24 * 3600:
        days = seconds / (24 * 3600)
        return f"{days:.1f} days"
    elif seconds >= 3600:
        hours = seconds / 3600
        return f"{hours:.1f} hours"
    elif seconds >= 60:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        return f"{seconds:.1f} seconds"
