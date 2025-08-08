import requests
import time
import threading
from main_node import app, blockchain  # Reuse logic from main_node.py

def register_with_peers(port):
    """Register this node with known peer nodes"""
    known_ports = [5000, 5001, 5002]  # All known node ports
    peers_to_register = [p for p in known_ports if p != port]
    
    registered_peers = []
    
    for peer_port in peers_to_register:
        try:
            # Register this node with the peer - use proper URL format
            node_address = f"http://127.0.0.1:{port}"
            response = requests.post(
                f"http://127.0.0.1:{peer_port}/add_node", 
                json={"nodes": [node_address]},
                timeout=5
            )
            
            if response.status_code == 201:
                registered_peers.append(peer_port)
                print(f"[INFO] Successfully registered with node {peer_port}")
                
                # Also register the peer with this node - use proper URL format
                peer_address = f"http://127.0.0.1:{peer_port}"
                blockchain.add_node(peer_address)
                
        except Exception as e:
            print(f"[WARNING] Could not register with node {peer_port}: {e}")
    
    return registered_peers

def periodic_network_sync(port):
    """Periodically sync with the network"""
    while True:
        try:
            time.sleep(30)  # Sync every 30 seconds
            
            # Try to replace chain with longer valid chain
            replaced = blockchain.replace_chain()
            if replaced:
                print(f"[SYNC] Chain updated from network")
            
            # Re-register with any new nodes that might have come online
            register_with_peers(port)
            
        except Exception as e:
            print(f"[SYNC] Error during network sync: {e}")

if __name__ == '__main__':
    PORT = 5002

    print(f"[INFO] Peer node starting on port {PORT}")
    
    # Wait a moment for other nodes to potentially start
    time.sleep(2)
    
    # Register with all known peer nodes
    registered_peers = register_with_peers(PORT)
    
    if registered_peers:
        print(f"[INFO] Successfully connected to {len(registered_peers)} peer nodes: {registered_peers}")
    else:
        print("[WARNING] Could not connect to any peer nodes")
    
    # Start periodic network synchronization in background
    sync_thread = threading.Thread(target=periodic_network_sync, args=(PORT,), daemon=True)
    sync_thread.start()
    
    print(f"[INFO] Node {PORT} ready for transactions and mining")
    print(f"[INFO] Network status: {len(blockchain.nodes)} connected peers")
    
    app.run(host='0.0.0.0', port=PORT)
