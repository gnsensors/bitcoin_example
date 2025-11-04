#!/usr/bin/env python3
"""
Educational Bitcoin Miner

This is a simple Bitcoin miner for learning purposes. It demonstrates:
- How Bitcoin's proof-of-work mining works
- How to connect to the Bitcoin network
- How block headers are structured
- How hashing and difficulty targets work

WARNING: This miner is EXTREMELY slow compared to real miners.
Real Bitcoin mining uses specialized hardware (ASICs) that are
millions of times faster. This is purely educational!

Usage:
    python main.py [--testnet] [--difficulty BITS]
"""

import argparse
import time
from block import BlockHeader, create_coinbase_transaction, calculate_merkle_root
from miner import Miner, estimate_time_to_find_block, format_hash_rate, format_time
from protocol import BitcoinNode


def create_demo_block(difficulty_bits: int = 0x1d00ffff) -> BlockHeader:
    """
    Create a demo block for mining practice.

    In real mining, you'd get this template from the network.
    For learning, we create a simplified version.

    Args:
        difficulty_bits: Mining difficulty (lower = harder)

    Returns:
        BlockHeader ready to mine
    """
    # Previous block hash (in real mining, this comes from the blockchain)
    # Using genesis block hash for testnet as example
    prev_block = bytes.fromhex(
        '000000000933ea01ad0ee984209779baaec3ced90fa3f408719526f8d77f4943'
    )

    # Create a coinbase transaction (miner reward)
    # Block height 1000000, reward 6.25 BTC (625000000 satoshis)
    # Sending to a dummy address
    pubkey_hash = b'\x00' * 20  # Dummy address
    coinbase_tx = create_coinbase_transaction(
        block_height=1000000,
        reward=625000000,
        extra_nonce=0,
        pubkey_hash=pubkey_hash
    )

    # Calculate merkle root (in real mining, many transactions)
    merkle_root = calculate_merkle_root([coinbase_tx])

    # Create block header
    header = BlockHeader(
        version=4,  # Current Bitcoin version
        prev_block=prev_block,
        merkle_root=merkle_root,
        timestamp=int(time.time()),
        bits=difficulty_bits,
        nonce=0
    )

    return header


def mine_demo_block(difficulty_bits: int = 0x1d00ffff):
    """
    Mine a demonstration block.

    Args:
        difficulty_bits: Mining difficulty
    """
    print("\n" + "="*70)
    print("Educational Bitcoin Miner")
    print("="*70)
    print("\nThis miner demonstrates how Bitcoin's proof-of-work system works.")
    print("It's intentionally simple and slow - real miners use specialized")
    print("hardware (ASICs) that are millions of times faster!\n")

    # Create block to mine
    header = create_demo_block(difficulty_bits)

    print(f"Block Details:")
    print(f"  Version: {header.version}")
    print(f"  Previous Block: {header.prev_block[::-1].hex()}")
    print(f"  Merkle Root: {header.merkle_root[::-1].hex()}")
    print(f"  Timestamp: {header.timestamp}")
    print(f"  Difficulty (bits): 0x{header.bits:08x}")
    print(f"  Starting Nonce: {header.nonce}")

    # Estimate time to find block
    print(f"\nEstimating hash rate...")
    test_start = time.time()
    test_hashes = 0
    while time.time() - test_start < 2.0:  # Test for 2 seconds
        _ = header.hash()
        test_hashes += 1

    hash_rate = test_hashes / (time.time() - test_start)
    print(f"Your hash rate: {format_hash_rate(hash_rate)}")

    estimated_time = estimate_time_to_find_block(difficulty_bits, hash_rate)
    print(f"Estimated time to find block: {format_time(estimated_time)}")

    # Calculate difficulty for reasonable mining time
    # Aim for ~1-5 minute solve time for demo
    target_time = 180  # 3 minutes
    target_hashes = hash_rate * target_time

    # Adjust difficulty to match target time
    # Higher bits value = easier mining
    suggested_bits = 0x1f0fffff  # Very easy difficulty for demo

    if estimated_time > 600:  # More than 10 minutes
        print(f"\n⚠️  WARNING: Current difficulty is too high!")
        print(f"   It would take {format_time(estimated_time)} on average.")
        print(f"   Suggesting easier difficulty: 0x{suggested_bits:08x}")

        response = input("\nUse easier difficulty? (y/n): ")
        if response.lower() == 'y':
            header.bits = suggested_bits
            estimated_time = estimate_time_to_find_block(suggested_bits, hash_rate)
            print(f"New estimated time: {format_time(estimated_time)}")

    # Start mining!
    print(f"\nStarting mining...")
    print(f"Press Ctrl+C to stop\n")

    miner = Miner(header)

    try:
        success = miner.mine()

        if success:
            print("\n✅ Successfully mined a block!")
            print(f"\nYou can verify this hash meets the target:")
            print(f"Block hash: {header.hash_hex()}")
            print(f"Target:     {header.bits_to_target(header.bits):064x}")
            print(f"Hash (int): {int.from_bytes(header.hash(), 'little'):064x}")
        else:
            print("\n❌ Mining failed - exhausted all nonces")

    except KeyboardInterrupt:
        print("\n\n⏸️  Mining stopped by user")
        print(f"Hashes computed: {miner.hashes_computed:,}")
        print(f"Time elapsed: {time.time() - miner.start_time:.2f} seconds")
        print(f"Hash rate: {format_hash_rate(miner.get_hash_rate())}")


def connect_to_testnet():
    """
    Connect to a Bitcoin testnet node.

    This demonstrates the network protocol but doesn't perform actual mining
    because getting block templates requires implementing the full mining protocol.
    """
    print("\n" + "="*70)
    print("Bitcoin Testnet Connection Demo")
    print("="*70)
    print("\nConnecting to Bitcoin testnet node...")
    print("This demonstrates the network protocol handshake.\n")

    # Public testnet nodes (may not always be available)
    testnet_nodes = [
        ("testnet-seed.bitcoin.jonasschnelli.ch", 18333),
        ("seed.tbtc.petertodd.org", 18333),
        ("testnet-seed.bluematt.me", 18333),
    ]

    for host, port in testnet_nodes:
        print(f"\nTrying {host}:{port}...")
        node = BitcoinNode(host, port, testnet=True)

        try:
            if node.connect():
                print(f"\n✅ Successfully connected to testnet!")
                print(f"   Node: {host}:{port}")
                print(f"\nConnection established. In a real miner, we would now:")
                print(f"   1. Request block templates using 'getblocktemplate'")
                print(f"   2. Mine the block")
                print(f"   3. Submit found blocks back to the network")
                print(f"\nFor this demo, we'll disconnect now.")

                node.disconnect()
                return True
        except Exception as e:
            print(f"   Failed: {e}")
            continue

    print(f"\n❌ Could not connect to any testnet nodes")
    print(f"   This is normal - public nodes may be offline or unreachable")
    print(f"   You can run your own Bitcoin testnet node to connect to")
    return False


def main():
    """Main entry point for the miner."""
    parser = argparse.ArgumentParser(
        description='Educational Bitcoin Miner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Mine a demo block with easy difficulty
  python main.py --demo --difficulty 0x1f0fffff

  # Connect to testnet (network demo)
  python main.py --testnet

  # Mine with custom difficulty
  python main.py --demo --difficulty 0x1d00ffff

Difficulty Notes:
  Lower bits value = harder mining (more zeros in hash)
  0x1f0fffff = Very easy (for quick demo)
  0x1d00ffff = Medium (may take hours)
  0x1900896c = Bitcoin's current difficulty (impossible for CPU)
        """
    )

    parser.add_argument(
        '--demo',
        action='store_true',
        help='Mine a demonstration block locally (default mode)'
    )

    parser.add_argument(
        '--testnet',
        action='store_true',
        help='Connect to Bitcoin testnet (network protocol demo)'
    )

    parser.add_argument(
        '--difficulty',
        type=lambda x: int(x, 0),  # Allow hex input like 0x1d00ffff
        default=0x1f0fffff,
        help='Mining difficulty in bits format (default: 0x1f0fffff - very easy)'
    )

    args = parser.parse_args()

    # Default to demo mode if nothing specified
    if not args.demo and not args.testnet:
        args.demo = True

    if args.testnet:
        connect_to_testnet()

    if args.demo:
        mine_demo_block(args.difficulty)


if __name__ == '__main__':
    main()
