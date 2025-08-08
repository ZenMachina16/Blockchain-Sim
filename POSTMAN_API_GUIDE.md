# Postman API Testing Guide - Blockchain Network

## 🚀 Prerequisites
1. Start all nodes first:
   ```bash
   python start_network.py
   ```
   Or manually start each node in separate terminals.

2. Wait 5-10 seconds for nodes to register with each other.

---

## 📋 Complete API Testing Sequence

### **STEP 1: Verify Network Status**
Check that all nodes are running and connected to each other.

**Call 1.1: Check Main Node Status**
```
GET http://127.0.0.1:5000/network_status
```
Expected Response:
```json
{
  "connected_nodes": ["127.0.0.1:5001", "127.0.0.1:5002"],
  "node_count": 2,
  "chain_length": 1,
  "pending_transactions": 0
}
```

**Call 1.2: Check Node 5001 Status**
```
GET http://127.0.0.1:5001/network_status
```

**Call 1.3: Check Node 5002 Status**
```
GET http://127.0.0.1:5002/network_status
```

---

### **STEP 2: Check Initial Blockchain State**
Verify all nodes have the same genesis block.

**Call 2.1: Get Main Node Chain**
```
GET http://127.0.0.1:5000/get_chain
```

**Call 2.2: Get Node 5001 Chain**
```
GET http://127.0.0.1:5001/get_chain
```

**Call 2.3: Get Node 5002 Chain**
```
GET http://127.0.0.1:5002/get_chain
```
All should return length: 1 with identical genesis blocks.

---

### **STEP 3: Check Initial Mempools**
Verify all mempools are empty initially.

**Call 3.1: Check Main Node Mempool**
```
GET http://127.0.0.1:5000/mempool
```

**Call 3.2: Check Node 5001 Mempool**
```
GET http://127.0.0.1:5001/mempool
```

**Call 3.3: Check Node 5002 Mempool**
```
GET http://127.0.0.1:5002/mempool
```
All should return: `"pending_count": 0, "mempool": []`

---

### **STEP 4: Create Single Transaction**
Create a transaction on the main node and verify it broadcasts to all nodes.

**Call 4.1: Create Transaction on Main Node**
```
POST http://127.0.0.1:5000/add_transaction
Content-Type: application/json

{
  "sender": "Alice",
  "receiver": "Bob", 
  "amount": 10
}
```
Expected Response:
```json
{
  "message": "Transaction will be added to Block 2",
  "transaction": {
    "sender": "Alice",
    "receiver": "Bob",
    "amount": 10
  }
}
```

**Call 4.2: Verify Transaction in Main Node Mempool**
```
GET http://127.0.0.1:5000/mempool
```
Should show 1 pending transaction.

**Call 4.3: Verify Transaction Broadcast to Node 5001**
```
GET http://127.0.0.1:5001/mempool
```
Should also show the same transaction (broadcasting worked!).

**Call 4.4: Verify Transaction Broadcast to Node 5002**
```
GET http://127.0.0.1:5002/mempool
```
Should also show the same transaction.

---

### **STEP 5: Create Multiple Transactions**
Use the `create_Transactions` method to add multiple transactions at once.

**Call 5.1: Create Multiple Transactions on Node 5001**
```
POST http://127.0.0.1:5001/create_transactions
Content-Type: application/json

{
  "transactions": [
    {"sender": "Bob", "receiver": "Charlie", "amount": 5},
    {"sender": "Charlie", "receiver": "Dave", "amount": 3},
    {"sender": "Dave", "receiver": "Alice", "amount": 2}
  ]
}
```
Expected Response:
```json
{
  "message": "3 transactions created successfully",
  "transactions": [...],
  "next_block_index": 2
}
```

**Call 5.2: Check All Node Mempools (Should now have 4 transactions total)**

Main Node:
```
GET http://127.0.0.1:5000/mempool
```

Node 5001:
```
GET http://127.0.0.1:5001/mempool
```

Node 5002:
```
GET http://127.0.0.1:5002/mempool
```
All should show `"pending_count": 4` with identical transactions.

---

### **STEP 6: Mining Block**
Mine a block and verify the golden nonce and transaction removal.

**Call 6.1: Mine Block on Node 5002**
```
GET http://127.0.0.1:5002/mine_block
```
Expected Response:
```json
{
  "message": "Block mined successfully!",
  "block": {
    "index": 2,
    "timestamp": "...",
    "proof": 12345,  // This is the golden nonce
    "previous_hash": "...",
    "transactions": [...]  // Should contain 4 transactions
  },
  "transactions_mined": 4
}
```

**Note**: Mining may take a few seconds to find the golden nonce with "000" leading zeros.

---

### **STEP 7: Verify Block Propagation**
Check that the mined block was broadcast to all nodes.

**Call 7.1: Check Main Node Chain (Should be length 2)**
```
GET http://127.0.0.1:5000/get_chain
```

**Call 7.2: Check Node 5001 Chain (Should be length 2)**
```
GET http://127.0.0.1:5001/get_chain
```

**Call 7.3: Check Node 5002 Chain (Should be length 2)**
```
GET http://127.0.0.1:5002/get_chain
```
All chains should be identical with 2 blocks.

---

### **STEP 8: Verify Mempool Cleanup**
Confirm transactions were removed from all mempools after mining.

**Call 8.1: Check Main Node Mempool (Should be empty)**
```
GET http://127.0.0.1:5000/mempool
```

**Call 8.2: Check Node 5001 Mempool (Should be empty)**
```
GET http://127.0.0.1:5001/mempool
```

**Call 8.3: Check Node 5002 Mempool (Should be empty)**
```
GET http://127.0.0.1:5002/mempool
```
All should return: `"pending_count": 0, "mempool": []`

---

### **STEP 9: Test Cross-Node Mining**
Add more transactions and mine from a different node.

**Call 9.1: Add Transaction on Node 5002**
```
POST http://127.0.0.1:5002/add_transaction
Content-Type: application/json

{
  "sender": "Eve",
  "receiver": "Frank",
  "amount": 15
}
```

**Call 9.2: Add Transaction on Main Node**
```
POST http://127.0.0.1:5000/add_transaction
Content-Type: application/json

{
  "sender": "Frank", 
  "receiver": "Eve",
  "amount": 8
}
```

**Call 9.3: Verify Both Transactions in All Mempools**
Check all three nodes - each should show 2 pending transactions.

**Call 9.4: Mine on Main Node This Time**
```
GET http://127.0.0.1:5000/mine_block
```

**Call 9.5: Verify All Chains Updated to Length 3**
Check all three nodes' chains.

---

### **STEP 10: Test Mining Without Transactions**
Verify mining is blocked when mempool is empty.

**Call 10.1: Try Mining with Empty Mempool**
```
GET http://127.0.0.1:5001/mine_block
```
Expected Response:
```json
{
  "message": "No transactions to mine"
}
```
Status Code: 400

---

## 🔄 **Complete Test Flow Summary**

### **Phase 1: Network Setup Verification**
1. `GET /network_status` on all nodes
2. `GET /get_chain` on all nodes  
3. `GET /mempool` on all nodes

### **Phase 2: Transaction Broadcasting Test**
4. `POST /add_transaction` on main node
5. `GET /mempool` on all nodes (verify broadcast)
6. `POST /create_transactions` on node 5001
7. `GET /mempool` on all nodes (verify broadcast)

### **Phase 3: Mining and Propagation Test**
8. `GET /mine_block` on node 5002
9. `GET /get_chain` on all nodes (verify block propagation)
10. `GET /mempool` on all nodes (verify cleanup)

### **Phase 4: Cross-Node Mining Test**
11. `POST /add_transaction` on different nodes
12. `GET /mine_block` on main node
13. `GET /get_chain` on all nodes (verify consistency)

### **Phase 5: Edge Cases**
14. `GET /mine_block` with empty mempool (should fail)

---

## 📊 **Expected Results at Each Step**

| Step | Main Node | Node 5001 | Node 5002 | What to Verify |
|------|-----------|-----------|-----------|----------------|
| 1-3  | 2 peers, 1 block, 0 tx | 2 peers, 1 block, 0 tx | 2 peers, 1 block, 0 tx | Network connectivity |
| 4    | 1 pending tx | 1 pending tx | 1 pending tx | Transaction broadcast |
| 5    | 4 pending tx | 4 pending tx | 4 pending tx | Batch transaction broadcast |
| 6-8  | 2 blocks, 0 tx | 2 blocks, 0 tx | 2 blocks, 0 tx | Mining & cleanup |
| 9    | 3 blocks, 0 tx | 3 blocks, 0 tx | 3 blocks, 0 tx | Cross-node mining |
| 10   | Error 400 | Error 400 | Error 400 | Mining validation |

---

## 🎯 **Key Features Demonstrated**

✅ **Transaction Broadcasting**: Transactions created on any node appear in all mempools  
✅ **Golden Nonce Mining**: Blocks have proof with "000" leading zeros  
✅ **Block Propagation**: Mined blocks instantly appear on all nodes  
✅ **Mempool Cleanup**: Transactions removed after mining  
✅ **Mining Validation**: Cannot mine empty blocks  
✅ **Network Consensus**: All nodes maintain identical chains  

This sequence proves your blockchain network is working perfectly across all nodes! 