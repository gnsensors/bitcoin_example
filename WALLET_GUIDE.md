# Bitcoin Wallet Guide

This guide explains how Bitcoin wallets work, how to create one, and how this miner can be connected to your wallet.

## Table of Contents

1. [How Bitcoin Wallets Work](#how-bitcoin-wallets-work)
2. [Creating a Bitcoin Wallet](#creating-a-bitcoin-wallet)
3. [Bitcoin Address Types](#bitcoin-address-types)
4. [Integrating Wallet with This Miner](#integrating-wallet-with-this-miner)
5. [Mining Pool Integration](#mining-pool-integration)

---

## How Bitcoin Wallets Work

### The Basics

A Bitcoin wallet doesn't actually store bitcoins. Instead, it stores **private keys** that prove you own certain bitcoins on the blockchain.

**Key Components:**

```
Private Key (Secret)
    ↓
Public Key (Derived from private key)
    ↓
Bitcoin Address (Hash of public key)
```

### The Cryptography

Bitcoin uses **Elliptic Curve Cryptography (secp256k1)**:

1. **Private Key**: A random 256-bit number (keep this SECRET!)
   - Example: `E9873D79C6D87DC0FB6A5778633389F4453213303DA61F20BD67FC233AA33262`

2. **Public Key**: Derived from private key using elliptic curve math
   - Cannot derive private key from public key (one-way function)
   - Example: `0250863ad64a87ae8a2fe83c1af1a8403cb53f53e486d8511dad8a04887e5b2352`

3. **Bitcoin Address**: Hash of public key (what you give to others)
   - Example: `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa` (Satoshi's first address)

### What Happens When You Receive Bitcoin

```
Someone sends BTC to your address
         ↓
Transaction recorded on blockchain
         ↓
Transaction "locked" to your address
         ↓
Only your private key can "unlock" it (spend it)
```

---

## Creating a Bitcoin Wallet

### Option 1: Software Wallet (Recommended for Learning)

**For Testnet (Safe for Learning):**

1. **Electrum** (Desktop - Best for learning)
   ```bash
   # Install Electrum
   sudo apt-get install python3-pyqt5
   pip install electrum

   # Run in testnet mode
   electrum --testnet
   ```
   - Create new wallet
   - Write down your **12-24 word seed phrase** (backup!)
   - Get a receiving address

2. **BlueWallet** (Mobile - iOS/Android)
   - Download from app store
   - Create testnet wallet
   - Easy to use interface

3. **Bitcoin Core** (Full Node - Advanced)
   ```bash
   # Download from bitcoin.org
   # Run in testnet mode
   bitcoind -testnet -daemon

   # Create wallet
   bitcoin-cli -testnet createwallet "my_mining_wallet"

   # Get new address
   bitcoin-cli -testnet getnewaddress
   ```

**For Mainnet (Real Bitcoin - Be Careful!):**

1. **Hardware Wallets** (Most Secure)
   - Ledger Nano S/X
   - Trezor Model T/One
   - Coldcard (Bitcoin-only)

2. **Software Wallets**
   - Electrum (Desktop)
   - BlueWallet (Mobile)
   - Sparrow Wallet (Desktop - excellent)

### Option 2: Create Wallet Programmatically

You can generate a wallet using Python:

```python
import hashlib
import ecdsa
import base58

def generate_bitcoin_wallet():
    """
    Generate a Bitcoin wallet (private key, public key, address).

    WARNING: This is educational only! Production wallets need:
    - Secure random number generation
    - Proper key derivation (BIP32/BIP44)
    - Secure storage
    - Backup mechanisms
    """

    # 1. Generate private key (32 random bytes)
    # IMPORTANT: Use secrets.token_bytes() for real wallets!
    private_key = hashlib.sha256(b"some random seed - DO NOT USE IN PRODUCTION").digest()

    # 2. Generate public key using elliptic curve (secp256k1)
    sk = ecdsa.SigningKey.from_string(private_key, curve=ecdsa.SECP256k1)
    vk = sk.get_verifying_key()
    public_key = b'\x04' + vk.to_string()  # Uncompressed public key

    # Compressed public key (more common)
    x = vk.to_string()[:32]
    y_is_even = vk.to_string()[32] % 2 == 0
    compressed_public_key = (b'\x02' if y_is_even else b'\x03') + x

    # 3. Create Bitcoin address (P2PKH - Pay to Public Key Hash)
    # Hash the public key
    sha256_hash = hashlib.sha256(compressed_public_key).digest()
    ripemd160_hash = hashlib.new('ripemd160', sha256_hash).digest()

    # Add version byte (0x00 for mainnet, 0x6f for testnet)
    versioned_hash = b'\x6f' + ripemd160_hash  # Testnet

    # Calculate checksum
    checksum = hashlib.sha256(hashlib.sha256(versioned_hash).digest()).digest()[:4]

    # Create address
    address = base58.b58encode(versioned_hash + checksum).decode('ascii')

    return {
        'private_key': private_key.hex(),
        'public_key': compressed_public_key.hex(),
        'address': address
    }

# Example usage:
wallet = generate_bitcoin_wallet()
print(f"Private Key: {wallet['private_key']}")
print(f"Public Key:  {wallet['public_key']}")
print(f"Address:     {wallet['address']}")
```

**Install dependencies:**
```bash
pip install ecdsa base58
```

---

## Bitcoin Address Types

Bitcoin has evolved to have several address types:

### 1. Legacy (P2PKH) - Starts with '1' (mainnet) or 'm'/'n' (testnet)
```
Example: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
```
- Original address format
- Largest transaction size (highest fees)
- Fully compatible with all wallets

### 2. Script Hash (P2SH) - Starts with '3' (mainnet) or '2' (testnet)
```
Example: 3J98t1WpEZ73CNmYviecrnyiWrnqRhWNLy
```
- Used for multisig and complex scripts
- Medium transaction size

### 3. SegWit (P2WPKH) - Starts with 'bc1' (mainnet) or 'tb1' (testnet)
```
Example: bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4
```
- Modern address format (2017+)
- Smallest transaction size (lowest fees)
- Native SegWit - most efficient

### 4. Taproot (P2TR) - Starts with 'bc1p' (mainnet) or 'tb1p' (testnet)
```
Example: bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr
```
- Newest address format (2021)
- Enhanced privacy and efficiency

**For This Miner:**
- Start with **Legacy (P2PKH)** - simplest to implement
- Can upgrade to SegWit later for efficiency

---

## Integrating Wallet with This Miner

### What You Need to Provide

To integrate your wallet, you need **ONE** of these:

**Option 1: Bitcoin Address (Simplest)**
```
Your testnet address: mzQN7fJXxxxxxxxxxxxxxxxxxxxxxx
```
- I'll convert this to the format needed for the coinbase transaction
- You can receive mining rewards at this address

**Option 2: Public Key Hash (More Advanced)**
```
Your pubkey hash: a1b2c3d4e5f6...
```
- This is what goes directly into the coinbase transaction
- Derived from your Bitcoin address

**Option 3: Extended Public Key (For Mining Pools)**
```
xpub6D4BDPcP2GTxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
- Allows generating multiple addresses (privacy)
- Used by mining pools

### How Integration Will Work

Once you provide an address, I'll modify the miner to:

1. **Decode your Bitcoin address** to get the public key hash
2. **Update `create_coinbase_transaction()`** to use your real address
3. **Add address validation** to ensure it's a valid testnet address
4. **Add wallet connection** (optional) to check balance

### Code Changes Needed

Here's a preview of what will be added:

```python
# wallet.py (new file)

def decode_base58_address(address: str) -> bytes:
    """
    Decode a Bitcoin address to get the public key hash.

    Args:
        address: Bitcoin address (e.g., 'mzQN7fJX...')

    Returns:
        20-byte public key hash
    """
    # Decode base58
    decoded = base58.b58decode(address)

    # Verify checksum
    payload = decoded[:-4]
    checksum = decoded[-4:]
    expected_checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]

    if checksum != expected_checksum:
        raise ValueError("Invalid address checksum")

    # Extract version and pubkey hash
    version = payload[0]
    pubkey_hash = payload[1:]

    # Verify testnet address (version should be 0x6f)
    if version != 0x6f:
        raise ValueError("Not a testnet address!")

    return pubkey_hash

# Usage in miner
your_address = "YOUR_TESTNET_ADDRESS_HERE"
pubkey_hash = decode_base58_address(your_address)

coinbase_tx = create_coinbase_transaction(
    block_height=1000000,
    reward=625000000,
    extra_nonce=0,
    pubkey_hash=pubkey_hash  # Now uses your real address!
)
```

### Getting Testnet Coins (For Testing)

Before mining, you can get free testnet coins to experiment:

**Testnet Faucets:**
- https://testnet-faucet.mempool.co/
- https://coinfaucet.eu/en/btc-testnet/
- https://bitcoinfaucet.uo1.net/

**Check Your Balance:**
- Block explorer: https://mempool.space/testnet
- Paste your address to see transactions

---

## Mining Pool Integration

### Why Use Mining Pools?

**Solo Mining Problems:**
- Current Bitcoin difficulty: ~50 trillion
- Your CPU: ~500,000 hashes/sec
- Time to find a block: **~3,000 years** on average
- Probability of finding block: ~0.000000001%

**Mining Pool Solution:**
- Combine power with thousands of miners
- Split rewards proportionally
- Get small, regular payouts instead of waiting years

### How Mining Pools Work

```
                    Mining Pool Server
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
    Miner 1            Miner 2            Miner 3
   (100 MH/s)         (200 MH/s)         (150 MH/s)
        │                  │                  │
        └──────────────────┴──────────────────┘
                    Total: 450 MH/s

Pool finds a block (25 BTC reward + fees)
    ↓
Miner 1 gets: (100/450) × 25 = 5.56 BTC
Miner 2 gets: (200/450) × 25 = 11.11 BTC
Miner 3 gets: (150/450) × 25 = 8.33 BTC
```

### Pool Protocols

**1. Stratum Protocol (Most Common)**

Modern mining pools use Stratum instead of Bitcoin's basic protocol:

```
Miner                          Pool Server
  │                                 │
  ├─── mining.subscribe ───────────>│  "I want to join"
  │<──── mining.notify ─────────────┤  "Here's work to do"
  │                                 │
  ├─── mining.submit ──────────────>│  "I found a share!"
  │<──── accepted ───────────────────┤  "Good job! +points"
  │                                 │
```

**Key Differences from Solo Mining:**
- Get **work templates** from pool (not full network)
- Submit **shares** (easier blocks) to prove you're working
- Pool submits actual blocks to Bitcoin network
- You get paid based on shares submitted

**2. Getwork (Deprecated)**
- Older protocol
- Less efficient
- Mostly replaced by Stratum

### Pool Integration Steps

To connect this miner to a pool:

#### 1. Choose a Pool

**Testnet Pools (For Learning):**
- Solo.ckpool (testnet mode)
- Public testnet pools are rare (testnet coins are worthless)

**Mainnet Pools (Real Bitcoin):**
- Slush Pool (oldest pool, great for learning)
- F2Pool
- AntPool
- Braiins Pool

#### 2. Get Pool Credentials

When you sign up, you get:
```
Pool URL:       stratum+tcp://pool.example.com:3333
Username:       your_wallet_address.worker_name
Password:       x (usually just 'x')
```

#### 3. Implement Stratum Protocol

New file needed: `stratum.py`

```python
class StratumClient:
    """
    Stratum mining protocol client.

    Connects to mining pool and receives work.
    """

    def __init__(self, pool_url: str, port: int, wallet_address: str, worker_name: str):
        self.pool_url = pool_url
        self.port = port
        self.wallet_address = wallet_address
        self.worker_name = worker_name
        self.socket = None

    def connect(self):
        """Connect to pool and subscribe."""
        # 1. Connect via TCP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.pool_url, self.port))

        # 2. Send subscribe message
        subscribe_msg = {
            "id": 1,
            "method": "mining.subscribe",
            "params": ["PythonMiner/1.0"]
        }
        self.send_json(subscribe_msg)

        # 3. Authorize with wallet address
        auth_msg = {
            "id": 2,
            "method": "mining.authorize",
            "params": [f"{self.wallet_address}.{self.worker_name}", "x"]
        }
        self.send_json(auth_msg)

    def get_work(self):
        """Receive mining work from pool."""
        # Pool sends mining.notify with block template
        response = self.receive_json()

        if response['method'] == 'mining.notify':
            job_id = response['params'][0]
            prev_hash = response['params'][1]
            coinbase1 = response['params'][2]
            coinbase2 = response['params'][3]
            merkle_branches = response['params'][4]
            version = response['params'][5]
            nbits = response['params'][6]
            ntime = response['params'][7]

            return {
                'job_id': job_id,
                'prev_hash': prev_hash,
                # ... etc
            }

    def submit_share(self, job_id: str, nonce: int, extra_nonce: int):
        """Submit a valid share to pool."""
        submit_msg = {
            "id": 3,
            "method": "mining.submit",
            "params": [
                f"{self.wallet_address}.{self.worker_name}",
                job_id,
                hex(extra_nonce)[2:],
                hex(nonce)[2:],
                hex(int(time.time()))[2:]
            ]
        }
        self.send_json(submit_msg)
```

#### 4. Share Difficulty

Pools use "share difficulty" - much easier than Bitcoin difficulty:

```
Bitcoin Difficulty:    50,000,000,000,000  (impossible for CPU)
Pool Share Difficulty:        10,000        (achievable in minutes)
```

- You mine at pool's easier difficulty
- Submit many "shares" to prove you're working
- When pool finds actual Bitcoin block, rewards distributed based on shares

### Pool Payment Models

**1. PPS (Pay Per Share)**
- Get paid for every share submitted
- Guaranteed payout
- Pool takes higher fee (1-4%)

**2. PPLNS (Pay Per Last N Shares)**
- Get paid only when pool finds block
- Based on your recent shares
- Lower fee (~1%)
- More variance

**3. SOLO**
- Keep 100% of block if you find it (minus small fee)
- No payout if you don't find block
- High risk, high reward

---

## What You Need to Do Next

### For Wallet Integration:

**Just provide ONE of these:**

1. **Your testnet Bitcoin address**
   ```
   Example: mzQN7fJXK8xxxxxxxxxxxxxx
   ```
   - Get this from Electrum, BlueWallet, or any testnet wallet
   - I'll decode it and integrate it into the miner

2. **Or I can generate a new wallet for you**
   - I'll create a new private key, public key, and address
   - You'll need to save the private key securely

### For Pool Integration:

**Provide pool details:**

```
Pool URL: stratum+tcp://pool.example.com:3333
Your wallet address: mzQN7fJXK8xxxxxxxxxxxxxx
Worker name: worker1
```

Then I'll:
1. Implement Stratum protocol
2. Connect to the pool
3. Receive work from pool
4. Submit shares automatically
5. Show your earnings

---

## Important Security Notes

### For Testnet (Learning):
✅ Safe to experiment
✅ Free coins from faucets
✅ Addresses can be shared publicly
✅ Private keys are low-risk (testnet coins are worthless)

### For Mainnet (Real Bitcoin):
⚠️ **NEVER share your private key**
⚠️ **NEVER store private keys in code**
⚠️ **Use hardware wallets for large amounts**
⚠️ **Backup your seed phrase offline**
⚠️ **Test everything on testnet first**

---

## Next Steps

**Ready to integrate? Provide me with:**

1. **For Solo Mining with Your Wallet:**
   - Your testnet Bitcoin address (starts with 'm' or 'n' or 'tb1')
   - Or tell me to generate a new wallet for you

2. **For Pool Mining:**
   - Pool URL and port
   - Your wallet address
   - Worker name (can be anything, e.g., "worker1")

Then I'll modify the code to:
- ✅ Use your real wallet address
- ✅ Create valid coinbase transactions
- ✅ (Optional) Connect to mining pool
- ✅ (Optional) Check your balance on block explorers

Let me know when you're ready!
