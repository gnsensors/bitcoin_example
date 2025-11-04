# Educational Bitcoin Miner 🪙

A simple, educational Bitcoin miner written in Python to help you understand how Bitcoin mining and the blockchain protocol work. This project demonstrates the core concepts of proof-of-work mining, block structure, and network communication.

**⚠️ IMPORTANT: This is for LEARNING ONLY!** This miner is millions of times slower than real Bitcoin miners which use specialized ASIC hardware. You will not make money with this - it's designed to teach you how mining works!

## What You'll Learn

- ✅ How Bitcoin's **proof-of-work** consensus mechanism works
- ✅ What a **block header** contains and how it's structured
- ✅ How **SHA-256 hashing** is used in mining
- ✅ How **difficulty targets** work
- ✅ How to connect to the **Bitcoin network** (testnet)
- ✅ How the **Bitcoin protocol** messaging works
- ✅ What **merkle roots** are and how they're calculated
- ✅ How **nonces** are used to find valid blocks

## Project Structure

```
bitcoin-miner/
├── block.py        # Block structure, hashing, and merkle root calculation
├── protocol.py     # Bitcoin network protocol implementation
├── miner.py        # Mining algorithm (proof-of-work)
├── main.py         # Main application entry point
├── requirements.txt # Python dependencies (none - uses stdlib!)
└── README.md       # This file
```

## How Bitcoin Mining Works

### 1. Block Structure

Every Bitcoin block has a header (80 bytes) containing:

```
┌─────────────────────────────────────────┐
│ Version (4 bytes)                       │  Block version
├─────────────────────────────────────────┤
│ Previous Block Hash (32 bytes)          │  Links to previous block
├─────────────────────────────────────────┤
│ Merkle Root (32 bytes)                  │  Summary of all transactions
├─────────────────────────────────────────┤
│ Timestamp (4 bytes)                     │  When block was created
├─────────────────────────────────────────┤
│ Bits/Difficulty (4 bytes)               │  Mining difficulty target
├─────────────────────────────────────────┤
│ Nonce (4 bytes)                         │  Number we change to mine
└─────────────────────────────────────────┘
```

### 2. Proof-of-Work Mining

The mining process is simple but computationally intensive:

```
1. Take the block header (80 bytes)
2. Hash it with SHA-256 twice: SHA-256(SHA-256(header))
3. Check if the hash is less than the target
4. If YES: Valid block found! 🎉
   If NO:  Increment nonce and try again (go to step 2)
```

The "difficulty" determines how small the hash must be. More difficulty = more zeros required at the start of the hash = more computation needed.

### 3. Example Mining

```
Target:     0000ffff00000000000000000000000000000000000000000000000000000000
Hash (bad): 8a4f3b2e1d9c8a7b6e5d4c3b2a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d
            ❌ Too large - doesn't start with enough zeros

Hash (good): 00003a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d1c0b9a8f7e6d5c4b3a2f
            ✅ Valid! Has enough leading zeros!
```

### 4. Network Connection

To mine real Bitcoin blocks, you need to:

1. **Connect** to a Bitcoin node using TCP/IP
2. **Handshake** with version/verack messages
3. **Request** block templates with getblocktemplate
4. **Mine** the block locally
5. **Submit** found blocks back to the network

This miner demonstrates steps 1-2 and simulates steps 3-4 with a demo block.

## Installation

No dependencies needed! Uses Python standard library only.

```bash
# Clone or download this project
cd bitcoin-miner

# Make main.py executable (optional)
chmod +x main.py
```

**Requirements:**
- Python 3.7 or higher
- No external packages needed!

## Usage

### Quick Start - Mine a Demo Block

This mines a simple block with easy difficulty (~1-5 minutes on a modern CPU):

```bash
python main.py --demo
```

### Connect to Bitcoin Testnet

This demonstrates the network protocol by connecting to a real testnet node:

```bash
python main.py --testnet
```

### Custom Difficulty Mining

Mine with different difficulty levels:

```bash
# Very easy (quick demo - seconds to minutes)
python main.py --demo --difficulty 0x1f0fffff

# Medium difficulty (could take hours)
python main.py --demo --difficulty 0x1d00ffff

# Real Bitcoin difficulty (impossible for CPU - would take millions of years!)
python main.py --demo --difficulty 0x1900896c
```

### All Options

```bash
python main.py --help
```

## Understanding the Code

### [block.py](block.py) - Block Structure

**Key Components:**

- **`BlockHeader`** class: Represents the 80-byte block header
  - `serialize()`: Converts header to bytes for hashing
  - `hash()`: Performs double SHA-256 hashing
  - `meets_target()`: Checks if hash is valid (below difficulty target)
  - `bits_to_target()`: Converts compact difficulty to full target value

- **`create_coinbase_transaction()`**: Creates the miner reward transaction

- **`calculate_merkle_root()`**: Builds merkle tree from transactions

**Key Concepts:**
```python
# Mining is just finding a nonce that makes the hash small enough
while not header.meets_target():
    header.nonce += 1  # Try next nonce
    # hash() is called inside meets_target()
```

### [protocol.py](protocol.py) - Network Protocol

**Key Components:**

- **`Message`** class: Bitcoin protocol message wrapper
  - All messages have: magic bytes, command, payload length, checksum, payload

- **`BitcoinNode`** class: Manages connection to Bitcoin nodes
  - `connect()`: Performs version/verack handshake
  - `send_message()`: Sends messages to node
  - `receive_message()`: Receives messages from node

**Key Concepts:**
```python
# Connect to testnet node
node = BitcoinNode("testnet-seed.bitcoin.jonasschnelli.ch", 18333)
node.connect()  # Performs handshake automatically

# All network communication uses the Message format:
# [magic][command][length][checksum][payload]
```

### [miner.py](miner.py) - Mining Engine

**Key Components:**

- **`Miner`** class: The actual mining algorithm
  - `mine()`: Main mining loop - tries nonces until valid hash found
  - `get_hash_rate()`: Calculate hashing performance

- **`estimate_time_to_find_block()`**: Predicts mining time based on difficulty

**Key Concepts:**
```python
# The mining loop is conceptually simple:
for nonce in range(0, 2**32):
    header.nonce = nonce
    if header.meets_target():
        print("Block found!")
        return
# In reality, it's optimized but this is the core idea
```

### [main.py](main.py) - Application

Orchestrates everything and provides the CLI interface.

## Example Output

```
======================================================================
Educational Bitcoin Miner
======================================================================

This miner demonstrates how Bitcoin's proof-of-work system works.
It's intentionally simple and slow - real miners use specialized
hardware (ASICs) that are millions of times faster!

Block Details:
  Version: 4
  Previous Block: 000000000933ea01ad0ee984209779baaec3ced90fa3f408719526f8d77f4943
  Merkle Root: 7c8b5e3d2f1a9e4c8d7f6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d1c0b9a8f7e6d
  Timestamp: 1699564821
  Difficulty (bits): 0x1f0fffff
  Starting Nonce: 0

Estimating hash rate...
Your hash rate: 523.45 KH/s

Starting mining...

======================================================================
Mining... Nonce: 1,234,567 | Hashes: 1,234,567 | Rate: 523.45 KH/s | Time: 2.4s
======================================================================

======================================================================
🎉 VALID BLOCK FOUND! 🎉
======================================================================
Block hash: 00000a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3e2d1c0b9a8f7e6d5c4b3a2f
Nonce: 2,847,392
Hashes computed: 2,847,392
Time elapsed: 5.44 seconds
Hash rate: 523,450.74 H/s
======================================================================
```

## Educational Exercises

Once you understand the code, try these challenges:

1. **Modify Difficulty**: Change the difficulty target and observe how it affects mining time
2. **Add Pool Mining**: Implement multiple mining threads with different nonce ranges
3. **Optimize Hashing**: Try to speed up the hash computation (hint: reduce Python overhead)
4. **Transaction Building**: Create real transaction structures instead of dummy coinbase
5. **Full Network Mining**: Implement getblocktemplate to mine real testnet blocks
6. **Visualize Mining**: Add a GUI to show mining progress and hash attempts
7. **Variable Block Time**: Implement difficulty adjustment (Bitcoin targets 10-minute blocks)

## How Real Bitcoin Mining Works

**Modern Bitcoin mining uses:**

1. **ASICs (Application-Specific Integrated Circuits)**: Custom chips designed ONLY for SHA-256
   - 100,000,000× faster than this Python miner
   - Modern ASICs: ~100 TH/s (100 trillion hashes/second)
   - This Python miner: ~500 KH/s (500 thousand hashes/second)

2. **Mining Pools**: Thousands of miners work together and share rewards
   - Individual mining is nearly impossible due to high difficulty
   - Pools distribute work and pay based on contribution

3. **Stratum Protocol**: Specialized mining protocol (more efficient than basic Bitcoin protocol)
   - Reduces bandwidth
   - Allows efficient work distribution

4. **Current Difficulty**: Changes every 2016 blocks (~2 weeks)
   - Targets 10-minute average block time
   - Currently so high that CPU mining would take millions of years per block

## Bitcoin Testnet

This miner can connect to Bitcoin's testnet - a parallel blockchain for testing:

- **Testnet coins have no value** (safe for experimentation)
- Same protocol as mainnet
- Lower difficulty (but still too high for CPU mining to be practical)
- Get free testnet coins from faucets for testing

**Testnet Resources:**
- Faucet: https://testnet-faucet.mempool.co/
- Explorer: https://mempool.space/testnet
- Seed nodes: Built into the miner

## Common Questions

**Q: Can I make money with this?**
A: No. This is educational only. Real Bitcoin mining requires specialized hardware and significant electricity costs.

**Q: How fast is this compared to real miners?**
A: Real ASIC miners are ~100,000,000× faster. This Python miner: ~500 KH/s. Modern ASIC: ~100 TH/s.

**Q: Why use double SHA-256?**
A: Bitcoin uses SHA-256(SHA-256(data)) for extra security against potential hash function attacks.

**Q: What's the nonce range?**
A: 0 to 4,294,967,295 (2³² - 1). If you exhaust all nonces, you'd modify the timestamp or coinbase transaction to get new hashes.

**Q: Why does the hash display in reverse?**
A: Bitcoin internally uses little-endian byte order but displays hashes in big-endian (reversed) for human readability.

**Q: Can this mine real Bitcoin?**
A: Technically yes if you connect to mainnet, but you'd need to run it for millions of years to find a single block. Modern mining difficulty is astronomically high.

## Further Learning

**Next Steps:**
1. Read the [Bitcoin whitepaper](https://bitcoin.org/bitcoin.pdf) by Satoshi Nakamoto
2. Explore [Bitcoin Developer Guide](https://developer.bitcoin.org/devguide/)
3. Study the [Bitcoin Core source code](https://github.com/bitcoin/bitcoin) (C++)
4. Learn about [mining pools and Stratum protocol](https://braiins.com/stratum-v2)
5. Understand [ASIC mining hardware](https://en.bitcoin.it/wiki/Mining_hardware_comparison)

**Related Topics:**
- Merkle trees and their role in blockchain
- UTXO (Unspent Transaction Output) model
- Script language for Bitcoin transactions
- Segregated Witness (SegWit)
- Lightning Network (Layer 2)

## Contributing

This is an educational project! Feel free to:
- Add comments to explain concepts better
- Optimize the code (while keeping it readable)
- Add visualization features
- Create tutorials or blog posts about it
- Port to other languages

## License

This code is released into the public domain for educational purposes. Use it to learn, teach, and experiment!

## Disclaimer

This software is for educational purposes only. The author is not responsible for any misuse or any damages caused by this code. Do not use this for actual Bitcoin mining operations.

## Acknowledgments

Built for learning and understanding Bitcoin's brilliant proof-of-work system. Thanks to Satoshi Nakamoto for creating Bitcoin and inspiring countless developers to learn about decentralized systems.

---

**Happy Mining! (Educationally) ⛏️**
