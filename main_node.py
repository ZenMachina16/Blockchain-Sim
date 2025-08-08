import datetime
import hashlib
import json
from flask import Flask, jsonify, request
from urllib.parse import urlparse
import requests
import time

app = Flask(__name__)

class Blockchain:
    def __init__(self):
        self.chain = []
        self.transactions = []
        self.nodes = set()
        self.create_block(proof=1, previous_hash='0')

    def create_block(self, proof, previous_hash):
        # Only create block if there are transactions or it's the genesis block
        if not self.transactions and len(self.chain) > 0:
            return None
            
        block = {
            'index': len(self.chain) + 1,
            'timestamp': str(datetime.datetime.now()),
            'proof': proof,
            'previous_hash': previous_hash,
            'transactions': self.transactions.copy()
        }
        # Remove transactions from mempool after including in block
        self.transactions = []
        self.chain.append(block)
        return block

    def get_previous_block(self):
        return self.chain[-1]

    def add_transaction(self, sender, receiver, amount):
        self.transactions.append({
            'sender': sender, 
            'receiver': receiver, 
            'amount': amount,
            'timestamp': str(datetime.datetime.now())
        })
        return self.get_previous_block()['index'] + 1

    def create_Transactions(self, transaction_data):
        """
        Create multiple transactions from a list of transaction data
        transaction_data: list of dictionaries with sender, receiver, amount
        """
        created_transactions = []
        for tx_data in transaction_data:
            if 'sender' in tx_data and 'receiver' in tx_data and 'amount' in tx_data:
                transaction = {
                    'sender': tx_data['sender'],
                    'receiver': tx_data['receiver'], 
                    'amount': tx_data['amount'],
                    'timestamp': str(datetime.datetime.now())
                }
                self.transactions.append(transaction)
                created_transactions.append(transaction)
                
                # Broadcast each transaction to all nodes
                self.broadcast_transaction(transaction)
        
        return created_transactions

    def proof_of_work(self, previous_proof, previous_hash):
        """
        Search for the golden nonce that produces a hash with '000' leading zeros
        """
        nonce = 1
        start_time = time.time()
        
        while True:
            # Create hash data including transactions for more security
            block_data = {
                'nonce': nonce,
                'previous_proof': previous_proof,
                'previous_hash': previous_hash,
                'transactions': self.transactions,
                'timestamp': str(datetime.datetime.now())
            }
            
            # Convert to string and hash
            data_string = json.dumps(block_data, sort_keys=True)
            hash_val = hashlib.sha256(data_string.encode()).hexdigest()
            
            # Check for golden nonce (3 leading zeros)
            if hash_val[:3] == "000":
                end_time = time.time()
                print(f"[MINING] Golden nonce found: {nonce} in {end_time - start_time:.2f} seconds")
                print(f"[MINING] Block hash: {hash_val}")
                return nonce
            
            nonce += 1
            
            # Optional: Print progress every 100000 attempts
            if nonce % 100000 == 0:
                print(f"[MINING] Searching... nonce: {nonce}, current hash: {hash_val[:10]}...")

    def hash(self, block):
        return hashlib.sha256(json.dumps(block, sort_keys=True).encode()).hexdigest()

    def is_chain_valid(self, chain):
        prev_block = chain[0]
        index = 1
        while index < len(chain):
            block = chain[index]
            if block['previous_hash'] != self.hash(prev_block):
                return False
            
            # Validate proof of work for each block
            block_data = {
                'nonce': block['proof'],
                'previous_proof': prev_block['proof'],
                'previous_hash': block['previous_hash'],
                'transactions': block['transactions'],
                'timestamp': block['timestamp']
            }
            data_string = json.dumps(block_data, sort_keys=True)
            if hashlib.sha256(data_string.encode()).hexdigest()[:3] != "000":
                return False
                
            prev_block = block
            index += 1
        return True

    def add_node(self, address):
        parsed = urlparse(address)
        # Only add valid nodes with proper host
        if parsed.netloc and parsed.netloc.strip():
            self.nodes.add(parsed.netloc)
            print(f"[NETWORK] Added node: {parsed.netloc}")
        else:
            print(f"[NETWORK] Rejected invalid node address: '{address}'")

    def replace_chain(self):
        longest_chain = None
        max_length = len(self.chain)
        for node in self.nodes:
            try:
                response = requests.get(f'http://{node}/get_chain', timeout=5)
                if response.status_code == 200:
                    length = response.json()['length']
                    chain = response.json()['chain']
                    if length > max_length and self.is_chain_valid(chain):
                        max_length = length
                        longest_chain = chain
                        print(f"[NETWORK] Found longer valid chain from {node}")
            except Exception as e:
                print(f"[NETWORK] Failed to connect to {node}: {e}")

        if longest_chain:
            self.chain = longest_chain
            return True
        return False

    def broadcast_transaction(self, transaction):
        """Broadcast transaction to all peer nodes"""
        for node in self.nodes:
            try:
                response = requests.post(
                    f'http://{node}/add_transaction?from_peer=1', 
                    json=transaction, 
                    timeout=5
                )
                if response.status_code == 201:
                    print(f"[BROADCAST] Transaction sent to {node}")
            except Exception as e:
                print(f"[BROADCAST] Failed to send transaction to {node}: {e}")

    def broadcast_block(self, block):
        """Broadcast mined block to all peer nodes"""
        for node in self.nodes:
            try:
                response = requests.post(
                    f'http://{node}/block_mined', 
                    json=block, 
                    timeout=5
                )
                if response.status_code == 200:
                    print(f"[BROADCAST] Block sent to {node}")
            except Exception as e:
                print(f"[BROADCAST] Failed to send block to {node}: {e}")

    def remove_mined_transactions(self, mined_transactions):
        """Remove transactions that were already mined from mempool"""
        original_count = len(self.transactions)
        self.transactions = [tx for tx in self.transactions if tx not in mined_transactions]
        removed_count = original_count - len(self.transactions)
        if removed_count > 0:
            print(f"[MEMPOOL] Removed {removed_count} mined transactions from mempool")


blockchain = Blockchain()

@app.route('/mine_block', methods=['GET'])
def mine_block():
    # Only mine if there are transactions in the mempool
    if not blockchain.transactions:
        return jsonify({'message': 'No transactions to mine'}), 400

    print(f"[MINING] Starting to mine block with {len(blockchain.transactions)} transactions")
    
    prev_block = blockchain.get_previous_block()
    
    # Search for golden nonce with proof of work
    proof = blockchain.proof_of_work(prev_block['proof'], blockchain.hash(prev_block))
    
    # Create block (this will remove transactions from mempool)
    block = blockchain.create_block(proof, blockchain.hash(prev_block))
    
    if block is None:
        return jsonify({'message': 'Failed to create block'}), 500

    # Broadcast the mined block to all nodes
    blockchain.broadcast_block(block)
    
    print(f"[MINING] Block {block['index']} mined successfully with {len(block['transactions'])} transactions")

    return jsonify({
        'message': 'Block mined successfully!', 
        'block': block,
        'transactions_mined': len(block['transactions'])
    }), 200


@app.route('/block_mined', methods=['POST'])
def block_mined():
    """Called by peers when a block is mined"""
    data = request.get_json()
    print(f"[NETWORK] Received mined block from peer: Block {data.get('index', 'unknown')}")
    
    # Replace chain if needed
    replaced = blockchain.replace_chain()
    
    # Remove mined transactions from mempool
    if 'transactions' in data and data['transactions']:
        blockchain.remove_mined_transactions(data['transactions'])
    
    return jsonify({
        'message': 'Block received and processed',
        'chain_replaced': replaced
    }), 200


@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    data = request.get_json()
    
    # Validate transaction data
    required_fields = ['sender', 'receiver', 'amount']
    if not all(field in data for field in required_fields):
        return jsonify({'message': 'Invalid transaction data'}), 400
    
    index = blockchain.add_transaction(data['sender'], data['receiver'], data['amount'])

    # Only broadcast if not from a peer node
    if not request.args.get('from_peer'):
        blockchain.broadcast_transaction(data)
        print(f"[TRANSACTION] New transaction: {data['sender']} -> {data['receiver']}: {data['amount']}")

    return jsonify({
        'message': f'Transaction will be added to Block {index}',
        'transaction': {
            'sender': data['sender'],
            'receiver': data['receiver'], 
            'amount': data['amount']
        }
    }), 201


@app.route('/create_transactions', methods=['POST'])
def create_transactions():
    """Create multiple transactions at once"""
    data = request.get_json()
    
    if 'transactions' not in data or not isinstance(data['transactions'], list):
        return jsonify({'message': 'Invalid transaction data format'}), 400
    
    created_transactions = blockchain.create_Transactions(data['transactions'])
    
    return jsonify({
        'message': f'{len(created_transactions)} transactions created successfully',
        'transactions': created_transactions,
        'next_block_index': blockchain.get_previous_block()['index'] + 1
    }), 201


@app.route('/get_chain', methods=['GET'])
def get_chain():
    return jsonify({
        'chain': blockchain.chain, 
        'length': len(blockchain.chain)
    }), 200


@app.route('/mempool', methods=['GET'])
def mempool():
    return jsonify({
        'mempool': blockchain.transactions, 
        'pending_count': len(blockchain.transactions)
    }), 200


@app.route('/add_node', methods=['POST'])
def add_node():
    data = request.get_json()
    
    if 'nodes' not in data:
        return jsonify({'message': 'No nodes provided'}), 400
    
    added_nodes = []
    rejected_nodes = []
    
    for node in data['nodes']:
        if node and node.strip():  # Check for non-empty node
            try:
                blockchain.add_node(node)
                added_nodes.append(node)
            except Exception as e:
                rejected_nodes.append(f"{node}: {str(e)}")
        else:
            rejected_nodes.append(f"Empty or invalid node: '{node}'")
        
    response_data = {
        'message': f'Processed {len(data["nodes"])} nodes',
        'added_nodes': added_nodes,
        'total_connected_nodes': list(blockchain.nodes)
    }
    
    if rejected_nodes:
        response_data['rejected_nodes'] = rejected_nodes
    
    return jsonify(response_data), 201


@app.route('/replace_chain', methods=['GET'])
def replace_chain():
    replaced = blockchain.replace_chain()
    message = 'Chain replaced with longer valid chain' if replaced else 'Chain is already up-to-date'
    
    return jsonify({
        'message': message,
        'chain_replaced': replaced,
        'chain': blockchain.chain
    }), 200


@app.route('/network_status', methods=['GET'])
def network_status():
    """Get network status and connected nodes"""
    return jsonify({
        'connected_nodes': list(blockchain.nodes),
        'node_count': len(blockchain.nodes),
        'chain_length': len(blockchain.chain),
        'pending_transactions': len(blockchain.transactions)
    }), 200


if __name__ == '__main__':
    print("[INFO] Main node starting on port 5000")
    print("[INFO] Available endpoints:")
    print("  - GET  /mine_block")
    print("  - POST /add_transaction")
    print("  - POST /create_transactions") 
    print("  - GET  /get_chain")
    print("  - GET  /mempool")
    print("  - POST /add_node")
    print("  - GET  /replace_chain")
    print("  - GET  /network_status")
    app.run(host='0.0.0.0', port=5000)
