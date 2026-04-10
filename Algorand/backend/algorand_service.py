import os
import logging
from dotenv import load_dotenv
from algosdk.v2client import algod
from algosdk import account, mnemonic, transaction
import config


# Configure logging
logger = logging.getLogger("algorand")

def send_payment(consent_hash: str, trace_id: str) -> str:
    """
    Sends a testnet Algorand payment transaction (self-transfer)
    with the consent hash embedded in the note field.
    """
    try:
        # Step 1: Load environment variables
        load_dotenv()
        
        algod_address = os.environ.get("ALGOD_ADDRESS")
        algod_token = os.environ.get("ALGOD_TOKEN")
        wallet_mnemonic = os.environ.get("WALLET_MNEMONIC")
        
        if not algod_address or not wallet_mnemonic:
            raise ValueError("Missing environment variables. Please check ALGOD_ADDRESS and WALLET_MNEMONIC.")

        # Step 2: Initialize Algod client
        logger.info(f"[TRACE:{trace_id}][ALGorand] Initializing client")
        algod_client = algod.AlgodClient(algod_token or "", algod_address)
        
        # Step 3: Recover account from mnemonic
        private_key = mnemonic.to_private_key(wallet_mnemonic)
        sender_address = account.address_from_private_key(private_key)
        logger.info(f"[TRACE:{trace_id}][ALGorand] Account loaded: {sender_address}")
        
        # Step 4: Get suggested transaction params
        params = algod_client.suggested_params()
        
        # Step 5: Build a payment transaction
        logger.info(f"[TRACE:{trace_id}][ALGorand] Building transaction")
        note = consent_hash.encode("utf-8")
        amount = config.API_COST  # Using centralized transaction cost
        
        unsigned_txn = transaction.PaymentTxn(
            sender=sender_address,
            sp=params,
            receiver=config.RECEIVER_ADDRESS,  # Using centralized platform receiver
            amt=amount,
            note=note
        )
        
        # Step 6: Sign transaction
        logger.info(f"[TRACE:{trace_id}][ALGorand] Signing transaction")
        signed_txn = unsigned_txn.sign(private_key)
        
        # Step 7: Send transaction
        logger.info(f"[TRACE:{trace_id}][ALGorand] Sending transaction")
        tx_id = algod_client.send_transaction(signed_txn)
        
        # Step 8: Wait for confirmation
        transaction.wait_for_confirmation(algod_client, txid=tx_id, wait_rounds=4)
        logger.info(f"[TRACE:{trace_id}][ALGorand] Transaction confirmed: {tx_id}")
        
        # Step 9: Return transaction ID
        return tx_id

    except Exception as e:
        logger.error(f"[TRACE:{trace_id}][ALGorand] Transaction failed: {e}")
        raise
