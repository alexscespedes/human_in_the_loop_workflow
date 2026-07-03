import os
import logging
import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Configure basic logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

load_dotenv()

class CreditApprovalTransaction(BaseModel):
    transaction_id: str
    customer_id: str
    # Added boundary constraints
    requested_amount: float = Field(..., gt=0, description="Amount must be positive.")
    justification: str
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Score between 0.0 and 1.0.")

class TeamsNotificationBroker:
    """Handles compilation and delivery of interactive Microsoft Teams Adaptive Cards."""
    
    def __init__(self):
        self.webhook_url = os.environ.get("TEAMS_WEBHOOK_URL")
        # Fail fast if the environment variable is missing
        if not self.webhook_url:
            raise ValueError("CRITICAL: TEAMS_WEBHOOK_URL environment variable is missing.")

    def build_adaptive_card(self, tx: CreditApprovalTransaction) -> dict:
        """Constructs an actionable JSON card conforming to Teams 1.5 Schema."""
        return {
            "type": "message",
            "attachments": [{
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "type": "AdaptiveCard",
                    "version": "1.5",
                    "body": [
                        {"type": "TextBlock", "text": "⚠️ AI Agent Guardrail: Approval Required", "weight": "Bolder", "size": "Large"},
                        {"type": "TextBlock", "text": "An autonomous credit issue requires executive validation.", "isSubdued": True},
                        {"type": "FactSet", "facts": [
                            {"title": "Transaction ID:", "value": tx.transaction_id},
                            {"title": "Customer ID:", "value": tx.customer_id},
                            {"title": "Amount:", "value": f"${tx.requested_amount:,.2f}"},
                            {"title": "AI Risk Score:", "value": f"{tx.risk_score * 100:.1f}%"},
                            {"title": "AI Reason:", "value": tx.justification}
                        ]}
                    ],
                    "actions": [
                        {
                            "type": "Action.Submit",
                            "title": "Approve Transaction",
                            "data": {
                                "action": "approve",
                                "transaction_id": tx.transaction_id
                            }
                        },
                        {
                            "type": "Action.Submit",
                            "title": "Reject & Flag",
                            "data": {
                                "action": "reject",
                                "transaction_id": tx.transaction_id
                            }
                        }
                    ]
                }
            }]
        }

    async def dispatch_to_teams(self, tx: CreditApprovalTransaction):
        """Sends the structured card to Teams and registers state as Pending."""
        card_payload = self.build_adaptive_card(tx)
        
        logging.info(f"[STATE STORE] Registering transaction {tx.transaction_id} as 'PendingApproval'...")
        # (In production, you would execute an upsert to Cosmos DB / Postgres here)
        
        logging.info("[DISPATCH] Sending interactive Adaptive Card to Teams Channel via Webhook...")
        
        try:
            # Uncomment for production
            # async with httpx.AsyncClient() as client:
            #     response = await client.post(self.webhook_url, json=card_payload, timeout=10.0)
            #     response.raise_for_status()
            
            logging.info("✅ Alert successfully published. System is waiting asynchronously.")
            
        except httpx.HTTPStatusError as http_err:
            logging.error(f"❌ HTTP error occurred while sending to Teams: {http_err.response.status_code} - {http_err.response.text}")
            raise
        except httpx.RequestError as req_err:
            logging.error(f"❌ Network error occurred while sending to Teams: {req_err}")
            raise

# --- Execution Simulation ---
if __name__ == "__main__":
    import asyncio
    
    # Simulate an agent determining that a $15,000 credit adjustment exceeds limits
    high_risk_tx = CreditApprovalTransaction(
        transaction_id="TX-88392-2026",
        customer_id="CUST-9921",
        requested_amount=15000.00,
        justification="Customer experienced service degradation during the Q3 API migration outage.",
        risk_score=0.12 
    )
    
    # Provide a dummy URL for the simulation so the ValueError isn't triggered locally
    os.environ["TEAMS_WEBHOOK_URL"] = "https://dummy-url.com/webhook"
    
    broker = TeamsNotificationBroker()
    asyncio.run(broker.dispatch_to_teams(high_risk_tx))