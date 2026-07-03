import sys
from typing import Dict, Any

class HumanApprovalReceiver:
    def __init__(self):
        print("[INIT] Initializing stateless listener. Fetching database contexts...")

    def process_manager_action(self, teams_payload: dict[str, Any]):
        action_data = teams_payload.get("action_data", {})
        action = action_data.get("action")
        tx_id = action_data.get("transaction_id")
        manager_identity = teams_payload.get("manager_user", "Unknown Manager")

        if not action or not tx_id:
            print("❌ Invalid payload schema received.")
            return
        
        print(f"\n[WEBHOOK RECEIVED] Action '{action.upper()}' performed by {manager_identity} on Transaction {tx_id}")

        print(f"[REHYDRATE] Fetching record {tx_id} from Cosmos DB state store...")

        if action == "approve":
            print(f"✅ State updated to 'Approved'. Calling SAP/ERP Core systems to post $15,000 credit.")
        elif action == "reject":
            print(f"🚫 State updated to 'Rejected'. Reversing pipeline changes and notifying customer service.")

if __name__ == "__main__":
    simulated_incoming_payload = {
        "manager_user": "sarah.finance@enterprise.com",
        "timestamp": "2026-06-20T19:00:00Z",
        "action_data": {
            "action": "approve",
            "transaction_id": "TX-88392-2026"
        }
    }

    receiver = HumanApprovalReceiver()
    receiver.process_manager_action(simulated_incoming_payload)