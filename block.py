"""
Bitcoin Block Structure

This module defines the core Bitcoin block structure and hashing operations.
Understanding these components is essential for mining.
"""

import hashlib
import struct
import time
from typing import Optional


class BlockHeader:
    """
    Bitcoin Block Header Structure (80 bytes total)

    Components:
    - version (4 bytes): Block version number
    - prev_block (32 bytes): Hash of previous block header
    - merkle_root (32 bytes): Hash of all transactions in the block
    - timestamp (4 bytes): Unix timestamp
    - bits (4 bytes): Difficulty target in compact format
    - nonce (4 bytes): Value miners increment to find valid hash

    The goal of mining is to find a nonce that produces a hash below the target.
    """

    def __init__(self, version: int, prev_block: bytes, merkle_root: bytes,
                 timestamp: int, bits: int, nonce: int = 0):
        self.version = version
        self.prev_block = prev_block  # 32 bytes
        self.merkle_root = merkle_root  # 32 bytes
        self.timestamp = timestamp
        self.bits = bits  # Difficulty target
        self.nonce = nonce

    def serialize(self) -> bytes:
        """
        Serialize block header to bytes for hashing.
        Bitcoin uses little-endian byte order.

        Returns:
            80-byte serialized block header
        """
        header = b''
        header += struct.pack('<I', self.version)  # 4 bytes, little-endian uint32
        header += self.prev_block  # 32 bytes (already in correct byte order)
        header += self.merkle_root  # 32 bytes
        header += struct.pack('<I', self.timestamp)  # 4 bytes
        header += struct.pack('<I', self.bits)  # 4 bytes
        header += struct.pack('<I', self.nonce)  # 4 bytes
        return header

    def hash(self) -> bytes:
        """
        Calculate the block hash using double SHA-256.

        Bitcoin uses SHA-256(SHA-256(header)) for block hashes.
        This is called "double hashing" and provides extra security.

        Returns:
            32-byte hash in internal byte order (needs reversing for display)
        """
        serialized = self.serialize()
        # First SHA-256
        first_hash = hashlib.sha256(serialized).digest()
        # Second SHA-256 (double hashing)
        second_hash = hashlib.sha256(first_hash).digest()
        return second_hash

    def hash_hex(self) -> str:
        """
        Get block hash as hex string (reversed for display).

        Bitcoin displays hashes in reverse byte order (big-endian).
        This is purely for display purposes.

        Returns:
            64-character hex string
        """
        return self.hash()[::-1].hex()

    def meets_target(self) -> bool:
        """
        Check if the current hash meets the difficulty target.

        The hash must be numerically less than the target derived from 'bits'.
        This is the core of proof-of-work mining.

        Returns:
            True if hash is below target (valid block found!)
        """
        block_hash = self.hash()
        target = self.bits_to_target(self.bits)

        # Convert hash to integer for comparison
        hash_int = int.from_bytes(block_hash, byteorder='little')
        return hash_int < target

    @staticmethod
    def bits_to_target(bits: int) -> int:
        """
        Convert compact 'bits' representation to full target value.

        The 'bits' field is a compact representation of the target:
        - First byte is the exponent (how many bytes)
        - Next 3 bytes are the coefficient

        Formula: target = coefficient * 256^(exponent - 3)

        Args:
            bits: Compact difficulty target

        Returns:
            Full 256-bit target as integer
        """
        # Extract exponent (first byte) and coefficient (next 3 bytes)
        exponent = bits >> 24
        coefficient = bits & 0xffffff

        # Calculate target
        target = coefficient * (256 ** (exponent - 3))
        return target

    @staticmethod
    def target_to_bits(target: int) -> int:
        """
        Convert full target value to compact 'bits' representation.

        Args:
            target: Full 256-bit target as integer

        Returns:
            Compact difficulty target
        """
        # Convert target to bytes
        target_bytes = target.to_bytes(32, byteorder='big')

        # Find first non-zero byte
        for i, byte in enumerate(target_bytes):
            if byte != 0:
                exponent = 32 - i
                coefficient = int.from_bytes(target_bytes[i:i+3], byteorder='big')
                break
        else:
            return 0

        # If high bit is set, we need to shift right
        if coefficient & 0x800000:
            coefficient >>= 8
            exponent += 1

        return (exponent << 24) | coefficient

    def __repr__(self) -> str:
        return (f"BlockHeader(version={self.version}, "
                f"prev={self.prev_block[:4].hex()}..., "
                f"merkle={self.merkle_root[:4].hex()}..., "
                f"time={self.timestamp}, bits={self.bits:08x}, "
                f"nonce={self.nonce})")


def create_coinbase_transaction(block_height: int, reward: int,
                                extra_nonce: int, pubkey_hash: bytes) -> bytes:
    """
    Create a coinbase transaction (the miner's reward).

    The coinbase transaction is special:
    - It's the first transaction in every block
    - It has no inputs (creates new bitcoins)
    - The output pays the miner

    Args:
        block_height: Current blockchain height
        reward: Mining reward in satoshis (50 BTC = 5,000,000,000 satoshis)
        extra_nonce: Additional nonce space for mining
        pubkey_hash: Miner's address hash

    Returns:
        Serialized transaction bytes
    """
    # This is a simplified coinbase - real ones are more complex
    # For learning purposes, we'll create a minimal version

    # Transaction version
    tx = struct.pack('<I', 2)

    # Input count (always 1 for coinbase)
    tx += struct.pack('<B', 1)

    # Input: previous output (null for coinbase)
    tx += b'\x00' * 32  # null hash
    tx += struct.pack('<I', 0xffffffff)  # null index

    # Coinbase script (contains block height and extra nonce)
    coinbase_script = struct.pack('<I', block_height) + struct.pack('<I', extra_nonce)
    tx += struct.pack('<B', len(coinbase_script))
    tx += coinbase_script

    # Sequence
    tx += struct.pack('<I', 0xffffffff)

    # Output count
    tx += struct.pack('<B', 1)

    # Output: reward amount
    tx += struct.pack('<Q', reward)

    # Output script (P2PKH - Pay to Public Key Hash)
    output_script = b'\x76\xa9\x14' + pubkey_hash + b'\x88\xac'
    tx += struct.pack('<B', len(output_script))
    tx += output_script

    # Locktime
    tx += struct.pack('<I', 0)

    return tx


def calculate_merkle_root(transactions: list[bytes]) -> bytes:
    """
    Calculate the Merkle root of a list of transactions.

    The Merkle root is a cryptographic commitment to all transactions.
    It's calculated by repeatedly hashing pairs of hashes until one remains.

    Process:
    1. Hash each transaction (double SHA-256)
    2. Pair up hashes and hash each pair together
    3. Repeat until only one hash remains (the root)

    Args:
        transactions: List of serialized transactions

    Returns:
        32-byte Merkle root
    """
    if not transactions:
        return b'\x00' * 32

    # Hash all transactions
    hashes = []
    for tx in transactions:
        tx_hash = hashlib.sha256(hashlib.sha256(tx).digest()).digest()
        hashes.append(tx_hash)

    # If odd number, duplicate the last hash
    if len(hashes) % 2 == 1:
        hashes.append(hashes[-1])

    # Keep hashing pairs until we have one hash
    while len(hashes) > 1:
        new_hashes = []
        for i in range(0, len(hashes), 2):
            pair = hashes[i] + hashes[i + 1]
            pair_hash = hashlib.sha256(hashlib.sha256(pair).digest()).digest()
            new_hashes.append(pair_hash)

        hashes = new_hashes

        # If odd number, duplicate the last hash
        if len(hashes) > 1 and len(hashes) % 2 == 1:
            hashes.append(hashes[-1])

    return hashes[0]
