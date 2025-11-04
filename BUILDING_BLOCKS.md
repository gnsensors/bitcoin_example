# Bitcoin Mining Building Blocks Explained

This document explains each component of the Bitcoin miner in detail, helping you understand how everything fits together.

## Table of Contents

1. [Cryptographic Hashing (SHA-256)](#1-cryptographic-hashing-sha-256)
2. [Block Structure](#2-block-structure)
3. [Proof-of-Work Algorithm](#3-proof-of-work-algorithm)
4. [Difficulty Target](#4-difficulty-target)
5. [Merkle Trees](#5-merkle-trees)
6. [Network Protocol](#6-network-protocol)
7. [Mining Process Flow](#7-mining-process-flow)

---

## 1. Cryptographic Hashing (SHA-256)

### What is a Hash?

A cryptographic hash function takes any input and produces a fixed-size output (the "hash"). SHA-256 always produces a 256-bit (32-byte) hash.

**Properties:**
- **Deterministic**: Same input always gives same output
- **One-way**: Can't reverse the hash to get the input
- **Avalanche effect**: Tiny input change completely changes the output
- **Collision-resistant**: Nearly impossible to find two inputs with same hash

### Example:

```python
import hashlib

# Hash some data
data = b"Hello Bitcoin"
hash1 = hashlib.sha256(data).digest()
print(hash1.hex())
# Output: 3a42b68f67f8b8b0d6e7c8d9a5b4c3d2e1f0a9b8c7d6e5f4a3b2c1d0e9f8a7b6

# Tiny change in input
data = b"Hello Bitcoi"  # Removed 'n'
hash2 = hashlib.sha256(data).digest()
print(hash2.hex())
# Output: COMPLETELY DIFFERENT!
```

### Double SHA-256

Bitcoin uses **double hashing** for extra security:

```python
def double_sha256(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()
```

This protects against potential "length extension" attacks on SHA-256.

**Where it's used in the code:**
- [`block.py:85-95`](block.py#L85-L95) - `BlockHeader.hash()` method

---

## 2. Block Structure

### Block Header (80 bytes)

Every Bitcoin block has a header containing exactly these fields in this order:

```
Byte Position │ Field          │ Size    │ Description
──────────────┼────────────────┼─────────┼─────────────────────────
0-3           │ Version        │ 4 bytes │ Block version number
4-35          │ Previous Hash  │ 32 bytes│ Hash of previous block
36-67         │ Merkle Root    │ 32 bytes│ Root of transaction tree
68-71         │ Timestamp      │ 4 bytes │ Unix timestamp
72-75         │ Bits           │ 4 bytes │ Difficulty target
76-79         │ Nonce          │ 4 bytes │ Mining nonce
```

### Byte Order (Endianness)

Bitcoin uses **little-endian** for most numeric fields internally, but displays hashes in **big-endian** (reversed).

```python
# Internal representation (little-endian)
version_bytes = struct.pack('<I', 4)  # '<' means little-endian
# Result: b'\x04\x00\x00\x00'

# Display hashes reversed for human readability
hash_display = hash_bytes[::-1].hex()  # [::-1] reverses the bytes
```

**Where it's used in the code:**
- [`block.py:33-55`](block.py#L33-L55) - `BlockHeader` class definition
- [`block.py:57-69`](block.py#L57-L69) - `serialize()` method

---

## 3. Proof-of-Work Algorithm

### The Core Concept

Proof-of-work is a computational puzzle where you must find a specific input that produces a hash meeting certain criteria.

**Bitcoin's Proof-of-Work:**
1. Take the 80-byte block header
2. Hash it with double SHA-256
3. Interpret the hash as a 256-bit number
4. Check: Is this number less than the target?
5. If NO: Change the nonce and try again
6. If YES: You found a valid block! 🎉

### Visual Example

```
Target:    0000ffff000000000000000000000000000000000000000000000000000000000
           ↑↑↑↑
           Must have at least this many leading zeros

Attempt 1: 8a4f3b2e1d9c8a7b6e5d4c3b2a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d
           ❌ Too large (no leading zeros)

Attempt 2: 00a1f3b2e1d9c8a7b6e5d4c3b2a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d
           ❌ Still too large (only 2 zeros)

...millions of attempts later...

Attempt 2847392: 0000f8a7b6e5d4c3b2a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d1c0b9a
                 ✅ Valid! (smaller than target)
```

### The Mining Loop

```python
nonce = 0
while True:
    header.nonce = nonce
    hash = double_sha256(header.serialize())

    if int.from_bytes(hash, 'little') < target:
        print("Block found!")
        break

    nonce += 1  # Try next nonce
```

**Where it's used in the code:**
- [`miner.py:30-117`](miner.py#L30-L117) - `Miner.mine()` method

---

## 4. Difficulty Target

### Compact Representation ("Bits")

The difficulty target is a 256-bit number, but Bitcoin stores it in a compact 32-bit format called "bits".

**Format:** `0xAABBCCDD`
- `AA` = Exponent (how many bytes)
- `BBCCDD` = Coefficient (the significant digits)

**Formula:** `target = coefficient × 256^(exponent - 3)`

### Example Conversion

```python
bits = 0x1d00ffff

# Extract parts
exponent = 0x1d  # = 29
coefficient = 0x00ffff  # = 65535

# Calculate target
target = 65535 × 256^(29-3)
target = 65535 × 256^26
target = 0x00000000ffff0000000000000000000000000000000000000000000000000000
```

### Difficulty and Leading Zeros

Lower target = more difficulty = more leading zeros required:

```
Bits: 0x1f0fffff (very easy)
Target: 0x0fffff0000000000000000000000000000000000000000000000000000000000
Zeros: ~4 leading zeros

Bits: 0x1d00ffff (medium)
Target: 0x00000000ffff0000000000000000000000000000000000000000000000000000
Zeros: ~8 leading zeros

Bits: 0x1900896c (current Bitcoin difficulty)
Target: 0x00000000000000000896c0000000000000000000000000000000000000000000
Zeros: ~19 leading zeros (incredibly difficult!)
```

**Where it's used in the code:**
- [`block.py:106-144`](block.py#L106-L144) - `bits_to_target()` and `target_to_bits()`

---

## 5. Merkle Trees

### What is a Merkle Tree?

A Merkle tree is a binary tree of hashes that provides a cryptographic "summary" of all transactions in a block.

### How It Works

```
Transactions:  [TX1]  [TX2]  [TX3]  [TX4]
                 │      │      │      │
Hash them:      H1     H2     H3     H4
                 │      │      │      │
Pair & hash:     └──┬───┘      └──┬───┘
                   H12           H34
                    │             │
Final hash:         └──────┬──────┘
                         ROOT (Merkle Root)
```

### Why Use Merkle Trees?

1. **Compact proof**: Can prove a transaction is in the block without showing all transactions
2. **Integrity**: Any change to any transaction changes the merkle root
3. **Efficiency**: Only need the root in the block header

### Example

```python
# Four transactions
tx1 = b"Alice pays Bob 1 BTC"
tx2 = b"Carol pays Dave 2 BTC"
tx3 = b"Eve pays Frank 0.5 BTC"
tx4 = b"Grace pays Henry 3 BTC"

# Hash each transaction
h1 = double_sha256(tx1)
h2 = double_sha256(tx2)
h3 = double_sha256(tx3)
h4 = double_sha256(tx4)

# Pair and hash
h12 = double_sha256(h1 + h2)
h34 = double_sha256(h3 + h4)

# Final root
merkle_root = double_sha256(h12 + h34)
```

**Where it's used in the code:**
- [`block.py:234-275`](block.py#L234-L275) - `calculate_merkle_root()` function

---

## 6. Network Protocol

### Bitcoin P2P Protocol

Bitcoin uses a peer-to-peer protocol over TCP. All messages follow this format:

```
┌────────────────┬─────────────────────────────────────┐
│ Magic (4)      │ Network identifier                  │
├────────────────┼─────────────────────────────────────┤
│ Command (12)   │ Message type (ASCII, null-padded)   │
├────────────────┼─────────────────────────────────────┤
│ Length (4)     │ Payload size in bytes               │
├────────────────┼─────────────────────────────────────┤
│ Checksum (4)   │ First 4 bytes of SHA256(SHA256(p))  │
├────────────────┼─────────────────────────────────────┤
│ Payload (var)  │ Actual message data                 │
└────────────────┴─────────────────────────────────────┘
```

### Network Magic Bytes

Different Bitcoin networks use different magic bytes:

```python
MAGIC_MAINNET = 0xD9B4BEF9  # Real Bitcoin
MAGIC_TESTNET = 0x0709110B  # Test network (safe for development)
MAGIC_REGTEST = 0xDAB5BFFA  # Regression test (local testing)
```

### Handshake Process

```
You                          Bitcoin Node
│                                 │
├─── version ──────────────────>  │  "Hi, I'm running version X"
│                                 │
│  <──────────────────── version ─┤  "Hi, I'm running version Y"
│                                 │
├─── verack ────────────────────> │  "I acknowledge your version"
│                                 │
│  <──────────────────── verack ──┤  "I acknowledge your version"
│                                 │
│    [Connection established]     │
```

### Common Message Types

- **version**: Protocol handshake
- **verack**: Acknowledge version
- **ping/pong**: Keep connection alive
- **getdata**: Request specific data
- **inv**: Inventory of available data
- **block**: Send a block
- **tx**: Send a transaction

**Where it's used in the code:**
- [`protocol.py:28-81`](protocol.py#L28-L81) - `Message` class
- [`protocol.py:162-297`](protocol.py#L162-L297) - `BitcoinNode` class

---

## 7. Mining Process Flow

### Complete Mining Flow

Here's how all the pieces fit together:

```
┌─────────────────────────────────────────────────────────────┐
│ 1. CONNECT TO NETWORK                                       │
│    - Connect to Bitcoin node via TCP                        │
│    - Perform version/verack handshake                       │
│    - Establish connection                                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. GET BLOCK TEMPLATE                                       │
│    - Request current block template from node               │
│    - Includes: previous block hash, current timestamp,      │
│      transactions to include, difficulty target             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. BUILD COINBASE TRANSACTION                               │
│    - Create transaction that pays mining reward to you      │
│    - Include block height, extra nonce, your address        │
│    - This is the first transaction in the block             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. CALCULATE MERKLE ROOT                                    │
│    - Collect all transactions                               │
│    - Build merkle tree                                      │
│    - Get merkle root (goes in block header)                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. BUILD BLOCK HEADER                                       │
│    - Version: 4 bytes                                       │
│    - Previous block hash: 32 bytes                          │
│    - Merkle root: 32 bytes                                  │
│    - Timestamp: 4 bytes                                     │
│    - Difficulty (bits): 4 bytes                             │
│    - Nonce: 4 bytes (starts at 0)                           │
│    Total: 80 bytes                                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. MINE! (Proof-of-Work)                                    │
│    ┌────────────────────────────────────────────────────┐   │
│    │ nonce = 0                                          │   │
│    │ while true:                                        │   │
│    │   hash = SHA256(SHA256(header))                    │   │
│    │   if hash < target:                                │   │
│    │     SUCCESS! Go to step 7                          │   │
│    │   nonce += 1                                       │   │
│    │   (repeat millions/billions of times)              │   │
│    └────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. SUBMIT BLOCK                                             │
│    - Send completed block to network                        │
│    - Other nodes validate it                                │
│    - If valid, added to blockchain                          │
│    - You receive mining reward!                             │
└─────────────────────────────────────────────────────────────┘
```

### Code Flow in This Project

```python
# 1. Connect to testnet
from protocol import BitcoinNode
node = BitcoinNode("testnet-seed.bitcoin.jonasschnelli.ch", 18333)
node.connect()

# 2. Create block template (simplified for demo)
from block import BlockHeader, create_coinbase_transaction, calculate_merkle_root

# 3. Build coinbase
coinbase = create_coinbase_transaction(
    block_height=1000000,
    reward=625000000,  # 6.25 BTC in satoshis
    extra_nonce=0,
    pubkey_hash=your_address
)

# 4. Calculate merkle root
merkle_root = calculate_merkle_root([coinbase])

# 5. Build header
header = BlockHeader(
    version=4,
    prev_block=previous_block_hash,
    merkle_root=merkle_root,
    timestamp=int(time.time()),
    bits=difficulty_target,
    nonce=0
)

# 6. Mine!
from miner import Miner
miner = Miner(header)
success = miner.mine()

# 7. If successful, submit to network (not implemented in demo)
if success:
    # node.send_block(header, transactions)
    print("Block found!")
```

---

## Performance Considerations

### Why is CPU Mining Slow?

**Python overhead:**
- Interpreted language
- Not optimized for repeated hashing
- ~500,000 H/s on modern CPU

**Modern ASIC miners:**
- Custom hardware designed ONLY for SHA-256
- Massively parallel (thousands of cores)
- ~100,000,000,000,000 H/s (100 TH/s)
- **200,000,000× faster than this Python miner!**

### Optimization Ideas

If you want to make this faster (for learning):

1. **Use C extensions**: Implement hashing in C
2. **PyPy**: Use PyPy instead of CPython (~2-5× faster)
3. **Multiprocessing**: Mine with multiple processes
4. **GPU mining**: Use OpenCL/CUDA (10-100× faster than CPU)
5. **Rust/C++**: Rewrite in compiled language (100× faster)

But remember: Even with all optimizations, CPU/GPU mining can't compete with ASICs for Bitcoin!

---

## Next Steps

Now that you understand the building blocks:

1. **Run the code**: Start with `simple_example.py`, then `main.py`
2. **Modify it**: Change difficulty, add features, experiment
3. **Read Bitcoin source**: Check out [Bitcoin Core](https://github.com/bitcoin/bitcoin)
4. **Learn more protocols**: Study Stratum, getblocktemplate
5. **Explore other blockchains**: Try mining on other proof-of-work chains
6. **Build something**: Create a block explorer, wallet, or other tool

---

## Additional Resources

- **Bitcoin Wiki**: https://en.bitcoin.it/wiki/Main_Page
- **Bitcoin Developer Reference**: https://developer.bitcoin.org/reference/
- **Mastering Bitcoin** (book by Andreas Antonopoulos)
- **Bitcoin Core source code**: https://github.com/bitcoin/bitcoin
- **Bitcoin Improvement Proposals (BIPs)**: https://github.com/bitcoin/bips

Happy learning! 🚀
