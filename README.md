# Blockchain Network Implementation

A complete peer-to-peer blockchain network with mining, transaction broadcasting, and network synchronization.

## 🚀 Features Implemented

### ✅ Core Requirements
- **`create_Transactions` method**: Create multiple transactions at once
- **Mining only with transactions**: Blocks are mined only when the transaction mempool is not empty
- **Transaction removal**: Transactions are automatically removed from mempool after mining
- **Golden Nonce Search**: Enhanced `proof_of_work()` method searches for nonce with "000" leading zeros
- **Cryptographic Puzzle**: All blocks must have hash with 3 leading zeros
- **Network Broadcasting**: Transactions and blocks are automatically broadcast across all connected nodes

### 🔧 Enhanced Features
- **Peer-to-Peer Networking**: Automatic node discovery and registration
- **Chain Synchronization**: Nodes automatically sync with the longest valid chain
- **Enhanced Security**: Improved proof-of-work algorithm including transaction data
- **Real-time Monitoring**: Network status and mempool monitoring
- **Comprehensive Logging**: Detailed logging for mining, broadcasting, and network events

## 📁 Project Structure

```
blockchain_labs/
├── main_node.py          # Main blockchain node (Port 5000)
├── node_5001.py          # Peer node 1 (Port 5001)  
├── node_5002.py          # Peer node 2 (Port 5002)
├── test_blockchain.py    # Comprehensive test script
├── start_network.py      # Network startup script
└── README.md            # This file
```

## 🏃‍♂️ Quick Start

### Method 1: Use the Startup Script (Recommended)
```bash
python start_network.py
```
This will start all nodes automatically and show you the network status.

### Method 2: Start Nodes Manually
```bash
# Terminal 1 - Main Node
python main_node.py

# Terminal 2 - Node 5001  
python node_5001.py

# Terminal 3 - Node 5002
python node_5002.py
```

### Run Tests
```bash
python test_blockchain.py
```

## 🌐 API Endpoints

All nodes expose the same REST API:

### Transaction Operations
- `POST /add_transaction` - Add a single transaction
- `POST /create_transactions` - Add multiple transactions at once
- `GET /mempool` - View pending transactions

### Mining Operations  
- `GET /mine_block` - Mine a new block (only if transactions exist)

### Blockchain Operations
- `GET /get_chain` - Get the full blockchain
- `GET /replace_chain` - Sync with network and update chain

### Network Operations
- `POST /add_node` - Add a peer node
- `GET /network_status` - Get network and node status

## 📝 Usage Examples

### Create Single Transaction
```bash
curl -X POST http://127.0.0.1:5000/add_transaction \
  -H "Content-Type: application/json" \
  -d '{"sender": "Alice", "receiver": "Bob", "amount": 10}'
```

### Create Multiple Transactions
```bash
curl -X POST http://127.0.0.1:5000/create_transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {"sender": "Alice", "receiver": "Bob", "amount": 5},
      {"sender": "Bob", "receiver": "Charlie", "amount": 3},
      {"sender": "Charlie", "receiver": "Alice", "amount": 2}
    ]
  }'
```

### Mine a Block
```bash
curl http://127.0.0.1:5000/mine_block
```

### Check Network Status
```bash
curl http://127.0.0.1:5000/network_status
```

## 🔍 Key Implementation Details

### Golden Nonce Mining
The `proof_of_work()` method searches for a nonce that produces a block hash with exactly 3 leading zeros ("000"). The algorithm includes:
- Transaction data for enhanced security
- Progress monitoring every 100,000 attempts
- Timing information for mining performance

### Network Broadcasting
- **Transactions**: Automatically broadcast to all peer nodes when created
- **Blocks**: Mined blocks are immediately broadcast to all peers
- **Chain Sync**: Nodes periodically check for longer valid chains

### Transaction Management
- Transactions include timestamps for better tracking
- Mempool automatically cleaned after mining
- Duplicate transaction prevention
- Validation of transaction data

## 🧪 Testing

The `test_blockchain.py` script demonstrates all features:

1. **Single Transaction Creation** - Tests basic transaction functionality
2. **Multiple Transaction Creation** - Tests the `create_Transactions` method
3. **Mempool Synchronization** - Verifies transactions are broadcast across network
4. **Golden Nonce Mining** - Tests mining with proof-of-work
5. **Block Propagation** - Verifies blocks are broadcast and chains sync
6. **Network Resilience** - Tests mining from different nodes

## 🚦 Network Behavior

### Automatic Features
- **Node Registration**: Nodes automatically discover and register with peers
- **Transaction Broadcasting**: All transactions are shared across the network
- **Block Propagation**: Mined blocks are immediately shared with all nodes
- **Chain Synchronization**: Nodes automatically adopt the longest valid chain
- **Mempool Cleanup**: Mined transactions are removed from all node mempools

### Mining Rules
- Mining only occurs when there are pending transactions
- Golden nonce must produce hash with "000" prefix
- Transactions are removed from mempool after successful mining
- Mined blocks are immediately broadcast to all peers

## 🔧 Configuration

### Adding More Nodes
To add additional nodes, create a new file (e.g., `node_5003.py`):
```python
import requests
import time
import threading
from main_node import app, blockchain

# Update the known_ports list in register_with_peers function
# Add 5003 to the list and update PORT = 5003
```

### Network Settings
- Default timeout for network requests: 5 seconds
- Chain synchronization interval: 30 seconds  
- Mining difficulty: 3 leading zeros ("000")

## 📊 Monitoring

Use the network status endpoint to monitor:
- Connected peer count
- Blockchain length
- Pending transaction count
- Node health status

Example output:
```json
{
  "connected_nodes": ["127.0.0.1:5001", "127.0.0.1:5002"],
  "node_count": 2,
  "chain_length": 3,
  "pending_transactions": 5
}
```

## 🎯 Success Criteria Verified

✅ **create_Transactions method**: Implemented and tested  
✅ **Mining only with transactions**: Enforced in mining logic  
✅ **Transaction removal**: Automatic mempool cleanup  
✅ **Golden nonce search**: Enhanced proof-of-work with "000" requirement  
✅ **Network broadcasting**: Full peer-to-peer transaction and block propagation  
✅ **Cross-node visibility**: Transactions visible in all node mempools  

The blockchain network is now fully functional with all requested features! 