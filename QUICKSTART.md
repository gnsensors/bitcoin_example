# Quick Start Guide

Get started mining (educationally) in 5 minutes!

## 1. Verify Python Installation

```bash
python3 --version
# Should be Python 3.7 or higher
```

## 2. Navigate to Project

```bash
cd /home/geofnoakes/bitcoin-miner
```

## 3. Run the Simple Example (30 seconds)

This is the absolute simplest mining demo - just the core concept:

```bash
python3 simple_example.py
```

**Expected output:**
```
Simple Bitcoin Mining Demo
==================================================
Target: 0000ffff00000000000000000000000000000000000000000000000000000000
Mining: Finding a nonce that makes hash < target

Trying nonce 100,000...
Trying nonce 200,000...
✅ FOUND VALID BLOCK!
Nonce: 347892
Hash: 0000a1f3b2e1d9c8a7b6e5d4c3b2a1f9e8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3
Hashes: 347,893
Time: 0.67 seconds
Hash rate: 519,541 H/s
```

## 4. Run the Full Miner (2-5 minutes)

This includes proper block structure, detailed logging, and Bitcoin protocol:

```bash
python3 main.py --demo
```

**What happens:**
1. Creates a proper 80-byte Bitcoin block header
2. Estimates your hash rate
3. Suggests appropriate difficulty
4. Mines until a valid block is found
5. Shows detailed statistics

## 5. Try Network Connection (optional)

Connect to a real Bitcoin testnet node:

```bash
python3 main.py --testnet
```

This demonstrates the protocol handshake with a real node!

## 6. Experiment with Difficulty

Mine with different difficulty levels:

```bash
# Very easy (seconds to minutes)
python3 main.py --demo --difficulty 0x1f0fffff

# Medium (could take hours - not recommended for first try)
python3 main.py --demo --difficulty 0x1d00ffff
```

## Understanding the Difficulty

The difficulty is represented in compact "bits" format:

| Bits       | Approximate Time | Leading Zeros | Description |
|------------|------------------|---------------|-------------|
| 0x1f0fffff | 1-5 minutes      | ~4 zeros      | Very easy (demo) |
| 0x1e0fffff | 15-30 minutes    | ~6 zeros      | Easy |
| 0x1d00ffff | Hours            | ~8 zeros      | Medium |
| 0x1900896c | Millions of years| ~19 zeros     | Real Bitcoin (impossible!) |

## Project Files Overview

```
bitcoin-miner/
├── simple_example.py      ← START HERE (simplest demo)
├── main.py               ← Full featured miner
├── block.py              ← Block structure & hashing
├── miner.py              ← Mining algorithm (proof-of-work)
├── protocol.py           ← Bitcoin network protocol
├── README.md             ← Full documentation
├── BUILDING_BLOCKS.md    ← Detailed explanations
└── QUICKSTART.md         ← This file
```

## What to Read Next

1. **Just want to see it work?** → Run `simple_example.py`
2. **Want full features?** → Run `main.py --demo`
3. **Want to understand the code?** → Read [BUILDING_BLOCKS.md](BUILDING_BLOCKS.md)
4. **Want to modify it?** → Read [README.md](README.md)

## Common Issues

### "Command not found: python3"

Try `python` instead:
```bash
python simple_example.py
```

### Mining takes too long

The difficulty might be too high. Use easier difficulty:
```bash
python3 main.py --demo --difficulty 0x1f0fffff
```

### Can't connect to testnet

This is normal - public testnet nodes may be offline or unreachable. The demo mode works without network connection:
```bash
python3 main.py --demo
```

## Learning Path

**Beginner:**
1. Run `simple_example.py` to see basic mining
2. Run `main.py --demo` to see full mining
3. Read the code comments in `simple_example.py`

**Intermediate:**
1. Read [BUILDING_BLOCKS.md](BUILDING_BLOCKS.md) - explains each component
2. Modify the difficulty and observe changes
3. Read the code in `block.py` and `miner.py`

**Advanced:**
1. Read [README.md](README.md) for complete documentation
2. Study the network protocol in `protocol.py`
3. Try the exercises in README.md
4. Modify the code to add new features

## Next Steps

After running the demos:

- **Experiment**: Try different difficulties, modify the code
- **Learn**: Read the building blocks documentation
- **Build**: Create your own blockchain project
- **Share**: Teach others about Bitcoin mining!

Happy mining! ⛏️
