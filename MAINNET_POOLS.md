# Bitcoin Mainnet Mining Pools Guide

This guide covers the best mining pools for connecting to the real Bitcoin network (mainnet) with this miner.

## ⚠️ IMPORTANT WARNING

**CPU Mining Bitcoin on Mainnet is NOT Profitable**

- Your CPU: ~500,000 hashes/second (0.5 MH/s)
- Modern ASIC: ~100,000,000,000,000 hashes/second (100 TH/s)
- **ASICs are 200,000,000× faster than your CPU**

**Reality Check:**
- Electricity cost: More than you'll earn
- Expected earnings: ~$0.000001 per month
- Time to mine 1 full block solo: ~3,000 years

**This is ONLY for learning how pools work, NOT for profit!**

---

## Recommended Mainnet Mining Pools

### 1. **Slush Pool** (Best for Learning) ⭐

**Why Slush Pool:**
- Oldest Bitcoin pool (since 2010)
- Excellent documentation
- Great for educational purposes
- Transparent and reputable
- Supports Stratum protocol

**Connection Details:**
```
Stratum URL: stratum+tcp://stratum.slushpool.com:3333
Port (Stratum): 3333
SSL Port: 3334
```

**Setup:**
1. Visit: https://slushpool.com/
2. Create account
3. Add your Bitcoin wallet address (mainnet)
4. Create a worker (e.g., "python_miner_01")
5. Get credentials:
   ```
   Username: your_slushpool_username.worker_name
   Password: anything (often just 'x')
   ```

**Payment:**
- Minimum payout: 0.001 BTC (~$45 at current prices)
- Fee: 2%
- Method: FPPS (Full Pay Per Share)

**CPU Mining Reality:**
- You'll earn ~$0.000001/day
- Would take ~100+ years to reach minimum payout
- **Use ONLY for learning, not profit**

---

### 2. **F2Pool** (Large, Well-Established)

**Why F2Pool:**
- One of the largest pools (~15% of network hashrate)
- Simple setup
- Good for testing

**Connection Details:**
```
Stratum URL: stratum+tcp://btc.f2pool.com:3333
Port: 3333
SSL Port: 3334
```

**Setup:**
1. Visit: https://www.f2pool.com/
2. Create account
3. Add wallet address
4. Username: `wallet_address.worker_name`

**Payment:**
- Minimum payout: 0.005 BTC (~$225)
- Fee: 2.5%
- Method: PPS+

---

### 3. **Braiins Pool** (Open Source, Stratum V2) ⭐

**Why Braiins:**
- Open source pool software
- Supports modern Stratum V2 protocol
- Excellent for learning advanced concepts
- Created by Bitcoin Core developers

**Connection Details:**
```
Stratum V1: stratum+tcp://stratum.braiins.com:3333
Stratum V2: stratum+tcp://v2.stratum.braiins.com:3333
```

**Setup:**
1. Visit: https://braiins.com/pool
2. Create account
3. Add wallet address
4. Create worker

**Payment:**
- Multiple payout schemes (FPPS, PPLNS, SOLO)
- Fee: 0-2% depending on scheme
- Can set custom payout threshold

---

### 4. **AntPool** (Largest Pool)

**Why AntPool:**
- Largest pool (~20% of network)
- Run by Bitmain (ASIC manufacturer)

**Connection Details:**
```
Stratum URL: stratum+tcp://stratum.antpool.com:3333
Port: 3333
SSL Port: 3334
```

**Setup:**
1. Visit: https://www.antpool.com/
2. Create account
3. Add sub-account for mining
4. Username: `username.worker_name`

**Payment:**
- Minimum payout: 0.001 BTC
- Fee: 1-2.5%
- Method: PPS+, PPLNS, SOLO

---

### 5. **Solo CK Pool** (For Solo Mining)

**Why Solo CK:**
- Free solo mining pool
- No fees if you find a block
- Keep 100% of block reward (6.25 BTC = ~$280,000)

**Connection Details:**
```
Stratum URL: stratum+tcp://solo.ckpool.org:3333
Port: 3333
```

**Setup:**
1. No signup required!
2. Username: `your_bitcoin_address`
3. Password: `x`

**Reality Check:**
- Probability of finding block with CPU: ~0.00000001%
- Expected time: ~3,000 years
- **ONLY for educational demonstration**
- If by miracle you find block, you get full 6.25 BTC!

---

## Pool Comparison Table

| Pool | Fee | Min Payout | Best For | Ease of Use |
|------|-----|-----------|----------|-------------|
| **Slush Pool** | 2% | 0.001 BTC | Learning | ⭐⭐⭐⭐⭐ |
| **F2Pool** | 2.5% | 0.005 BTC | Testing | ⭐⭐⭐⭐ |
| **Braiins** | 0-2% | Custom | Advanced learning | ⭐⭐⭐ |
| **AntPool** | 1-2.5% | 0.001 BTC | Professional | ⭐⭐⭐ |
| **Solo CK** | 0% | No minimum | Lottery/Demo | ⭐⭐⭐⭐⭐ |

---

## Which Pool Should You Use?

### For This Educational Project:

**Best Choice: Solo CK Pool** ⭐
- No signup required
- No fees
- Simplest connection
- Perfect for demonstrating the concept
- Won't actually earn anything (but that's not the point)

**Connection:**
```python
pool_url = "solo.ckpool.org"
port = 3333
username = "YOUR_MAINNET_BITCOIN_ADDRESS"  # e.g., 1A1zP1eP...
password = "x"
worker_name = "python_miner"
```

**Second Choice: Slush Pool**
- If you want to see actual (tiny) earnings
- Good dashboard showing statistics
- Educational and transparent

---

## Connection Examples

### Solo CK Pool (Recommended for Demo)

```python
from stratum import StratumClient

# No account needed!
pool = StratumClient(
    pool_url="solo.ckpool.org",
    port=3333,
    username="YOUR_BITCOIN_ADDRESS",  # Must be mainnet address (starts with 1, 3, or bc1)
    password="x"
)

pool.connect()
work = pool.get_work()
# Mine the work...
pool.submit_share(work['job_id'], nonce, extra_nonce)
```

### Slush Pool (Recommended for Learning)

```python
from stratum import StratumClient

# Requires account at slushpool.com
pool = StratumClient(
    pool_url="stratum.slushpool.com",
    port=3333,
    username="your_username.worker_name",
    password="x"  # Can be anything
)

pool.connect()
work = pool.get_work()
# Mine the work...
pool.submit_share(work['job_id'], nonce, extra_nonce)
```

---

## Getting Your Mainnet Wallet Address

You need a **mainnet Bitcoin address** to connect to pools.

### Option 1: Electrum (Recommended)

```bash
# Install Electrum
electrum

# NOT --testnet this time! (mainnet is default)
```

1. Create new wallet
2. **SAVE YOUR SEED PHRASE** (12-24 words) - write it down!
3. Go to Receive tab
4. Copy your address (starts with `1`, `3`, or `bc1`)

Example: `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa`

### Option 2: Hardware Wallet (Most Secure)

If you have a Ledger or Trezor:
1. Set up device
2. Get a receiving address
3. Use that address for pool mining

### Option 3: Generate Programmatically (Advanced)

I can generate a wallet for you, but you'd need to:
- Store the private key securely
- This is for learning only
- NOT recommended for storing significant amounts

---

## Payment Thresholds & Realities

### With CPU Mining (~0.5 MH/s):

**Slush Pool:**
- Earnings: ~$0.000003/day
- Min payout: 0.001 BTC (~$45)
- Time to payout: ~41,000 years
- **Reality: You'll never reach minimum**

**Solo CK Pool:**
- Earnings: $0 until you find a block
- Block reward: 6.25 BTC (~$280,000)
- Probability: ~0.00000001% per day
- Expected time: ~3,000 years
- **Reality: Extremely unlikely to ever find a block**

### Why Join a Pool Anyway?

**Even though it's not profitable, you'll learn:**
1. How Stratum protocol works
2. How pools distribute work
3. How shares are submitted
4. How mining pools operate
5. Real-world Bitcoin mining concepts

**You won't make money, but you'll gain knowledge!**

---

## Security Considerations

### For Learning/Testing:
- Use a fresh wallet address
- Don't reuse addresses that hold real funds
- Create a dedicated "mining demo" wallet
- Keep only minimal funds (or none) in it

### Pool Account Security:
- Use unique, strong password
- Enable 2FA if available
- Don't store significant funds in pool account
- Withdraw to your personal wallet regularly

### Private Key Safety:
- **NEVER put private keys in the code**
- **NEVER commit private keys to git**
- Only use wallet addresses (public info)
- For mainnet, use hardware wallet for large amounts

---

## Step-by-Step: Connect This Miner to Mainnet Pool

### Recommended Path: Solo CK Pool (Simplest)

**Step 1: Get a Bitcoin Address**
```bash
# Install Electrum
electrum

# Create wallet, get address
# Example: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
```

**Step 2: Provide Me With:**
```
Pool: Solo CK Pool
Your mainnet address: 1A1zP1eP...
```

**Step 3: I'll Create:**
- `stratum.py` - Stratum protocol implementation
- `pool_miner.py` - Pool mining script
- Update `main.py` - Add `--pool` option

**Step 4: Run the Miner:**
```bash
python3 main.py --pool --address YOUR_ADDRESS
```

**Step 5: Watch It Work:**
- Connects to pool
- Receives work
- Mines and submits shares
- You learn how it all works!

---

## Alternative: Testnet Pool First

**Honestly, for learning, I recommend starting with testnet:**

1. **Create testnet wallet** (Electrum --testnet)
2. **Connect to testnet pool** (few exist, but we can simulate)
3. **Test everything** with zero risk
4. **Then** move to mainnet if desired

**Why?**
- Same learning experience
- Zero financial risk
- Can actually experiment freely
- No stress about losing real money

---

## My Recommendation

**For This Project:**

1. **Start with testnet**
   - Create testnet wallet
   - Mine in demo mode
   - Get free testnet coins from faucet
   - Learn without risk

2. **Then, if you want, try mainnet pool**
   - Solo CK Pool (simplest, no signup)
   - Use fresh wallet with $0 balance
   - Just to see how it works
   - Understand you won't earn meaningful money

3. **Don't expect profit**
   - This is educational only
   - Real mining requires $10,000+ in ASIC hardware
   - Plus cheap electricity
   - Plus warehouse space
   - CPU mining is for learning only

---

## What Do You Want to Do?

**Tell me which path you prefer:**

**Option A: Testnet First (Recommended)**
- I generate testnet wallet OR you provide testnet address
- We test everything safely
- Free coins, no risk

**Option B: Mainnet Solo CK Pool**
- You provide mainnet address (from Electrum/other wallet)
- I implement Stratum protocol
- Connect to Solo CK Pool
- See real Bitcoin mining in action (educational only)

**Option C: Mainnet Slush Pool**
- You create Slush Pool account
- Provide username/worker credentials
- I implement full pool integration
- See statistics, tiny earnings

**Option D: Just Generate Mainnet Wallet for Demo**
- I generate a mainnet wallet address
- You save the private keys
- We use it for demonstration
- You can keep the wallet for future use

Let me know which path you'd like to take!
