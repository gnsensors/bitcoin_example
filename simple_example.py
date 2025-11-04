#!/usr/bin/env python3
"""
Simplest Possible Bitcoin Mining Example

This is a minimal example showing the core concept of Bitcoin mining
in the simplest way possible - just 40 lines of code!

This demonstrates ONLY the mining concept. For full implementation
with network connectivity, see main.py
"""

import hashlib
import struct
import time


def double_sha256(data: bytes) -> bytes:
    """Hash data twice with SHA-256 (Bitcoin's method)"""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def mine_simple_block():
    """
    Mine a block with simplified structure.

    This shows the core mining concept without all the complexity.
    """
    print("Simple Bitcoin Mining Demo")
    print("=" * 50)

    # Simplified block header (just the essentials)
    block_data = b"Hello Bitcoin!"  # In real Bitcoin, this is 80 bytes
    target = 0x0000ffff00000000000000000000000000000000000000000000000000000000

    print(f"Target: {target:064x}")
    print(f"Mining: Finding a nonce that makes hash < target\n")

    nonce = 0
    start_time = time.time()

    # The mining loop - keep trying nonces until we find a valid hash
    while True:
        # Create block with current nonce
        block_with_nonce = block_data + struct.pack('<I', nonce)

        # Hash it (double SHA-256 like Bitcoin)
        block_hash = double_sha256(block_with_nonce)

        # Convert hash to number for comparison
        hash_as_number = int.from_bytes(block_hash, 'little')

        # Check if we found a valid block!
        if hash_as_number < target:
            elapsed = time.time() - start_time
            print(f"✅ FOUND VALID BLOCK!")
            print(f"Nonce: {nonce}")
            print(f"Hash:  {block_hash[::-1].hex()}")  # Reversed for display
            print(f"Hashes: {nonce + 1:,}")
            print(f"Time: {elapsed:.2f} seconds")
            print(f"Hash rate: {(nonce + 1)/elapsed:,.0f} H/s")
            break

        # Report progress every 100,000 hashes
        if nonce % 100000 == 0 and nonce > 0:
            print(f"Trying nonce {nonce:,}...")

        nonce += 1

        # Safety limit (remove this for real mining)
        if nonce > 10000000:
            print("Stopped at 10 million attempts for demo")
            break


if __name__ == '__main__':
    mine_simple_block()

    print("\n" + "=" * 50)
    print("This is the core concept of Bitcoin mining!")
    print("Real Bitcoin mining:")
    print("  - Uses exact 80-byte block header structure")
    print("  - Much higher difficulty (more zeros required)")
    print("  - Connects to network to get/submit blocks")
    print("  - Uses ASIC hardware (millions of times faster)")
    print("\nSee main.py for full implementation!")
