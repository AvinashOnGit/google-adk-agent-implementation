import json
import os
from typing import List, Dict, Any

DB_FILE = "demo_db.json"

def load_db() -> Dict:
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    db = {"users": [], "accounts": [], "cards": [], "transactions": []}
    save_db(db)
    return db

def save_db(db: Dict):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

# ================== SHARED TOOLS (used by all sub-agents) ==================
async def get_list_of_accounts(user_id: str = None, user_name: str = None) -> Dict[str, Any]:
    db = load_db()
    if not user_id and not user_name:
        return {"status": "ambiguous", "message": "Please provide user_id or user_name."}
    user = next((u for u in db["users"] if u["user_id"] == user_id or u["user_name"].lower() == user_name.lower()), None)
    if not user:
        return {"status": "error", "message": "User not found."}
    accounts = [a for a in db["accounts"] if a["user_id"] == user["user_id"]]
    return {"status": "deterministic", "user": user["user_name"], "accounts": accounts}

async def get_account_balance(account_ids: List[str]) -> Dict[str, Any]:
    db = load_db()
    if not account_ids:
        return {"status": "ambiguous", "message": "Please specify one or more account IDs."}
    balances = {}
    for aid in account_ids:
        acc = next((a for a in db["accounts"] if a["account_id"] == aid), None)
        if acc:
            balances[aid] = acc["balance"]
    return {"status": "deterministic", "balances": balances} if balances else {"status": "error", "message": "No accounts found."}

async def transfer_amount(source_account: str, target_account: str, amount: float, user_id: str = None) -> Dict[str, Any]:
    db = load_db()
    source = next((a for a in db["accounts"] if a["account_id"] == source_account), None)
    target = next((a for a in db["accounts"] if a["account_id"] == target_account), None)
    if not source or not target:
        return {"status": "error", "message": "Invalid source or target account."}
    if source["balance"] < amount:
        return {"status": "non_deterministic", "message": f"Insufficient balance (${source['balance']}). Confirm transfer anyway?"}
    source["balance"] -= amount
    target["balance"] += amount
    tx = {
        "tx_id": f"tx{len(db['transactions'])+1:04d}",
        "source": source_account,
        "target": target_account,
        "amount": amount,
        "date": "2026-02-20"
    }
    db["transactions"].append(tx)
    save_db(db)
    return {"status": "deterministic", "message": f"✅ Transferred ${amount:.2f} from {source_account} to {target_account}. New source balance: ${source['balance']:.2f}"}

# Add more (get_transactions, get_card_details, freeze_card, etc.) the same way...
async def get_card_details(card_id: str) -> Dict:
    db = load_db()
    card = next((c for c in db["cards"] if c["card_id"] == card_id), None)
    return {"status": "deterministic", "card": card} if card else {"status": "error", "message": "Card not found."}

# Export all
TOOLS = [get_list_of_accounts, get_account_balance, transfer_amount, get_card_details]