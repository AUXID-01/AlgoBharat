import os
import logging
from dotenv import load_dotenv
from algosdk.v2client import algod
from algosdk import account, mnemonic, transaction
import config


# Configure logging
logger = logging.getLogger("algorand")

import base64

def send_atomic_transaction(consent_hash: str, purpose: str, trace_id: str) -> dict:
    """
    Sends an atomic Algorand transaction group:
    Txn 0: PaymentTxn for API cost
    Txn 1: ApplicationCallTxn (Smart contract log registry)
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
        
        # Txn 0: PaymentTxn
        logger.info(f"[TRACE:{trace_id}][ALGorand] Building PaymentTxn")
        txn0 = transaction.PaymentTxn(
            sender=sender_address,
            sp=params,
            receiver=config.RECEIVER_ADDRESS,
            amt=config.API_COST
        )

        # Txn 1: ApplicationCallTxn
        logger.info(f"[TRACE:{trace_id}][ALGorand] Building ApplicationCallTxn")
        app_args = [
            consent_hash.encode("utf-8"),
            purpose.encode("utf-8")
        ]
        txn1 = transaction.ApplicationCallTxn(
            sender=sender_address,
            sp=params,
            index=config.APP_ID,
            on_complete=transaction.OnComplete.NoOpOC,
            app_args=app_args
        )

        # Assign Group ID
        logger.info(f"[TRACE:{trace_id}][ALGorand] Assigning Group ID")
        transaction.assign_group_id([txn0, txn1])

        # Sign both transactions
        logger.info(f"[TRACE:{trace_id}][ALGorand] Signing group transactions")
        signed_txn0 = txn0.sign(private_key)
        signed_txn1 = txn1.sign(private_key)

        # Broadcast
        signed_group = [signed_txn0, signed_txn1]
        logger.info(f"[TRACE:{trace_id}][ALGorand] Sending atomic group")
        tx_id = algod_client.send_transactions(signed_group)

        # Wait for confirmation on the first txn ID
        transaction.wait_for_confirmation(algod_client, txid=tx_id, wait_rounds=4)
        logger.info(f"[TRACE:{trace_id}][ALGorand] Atomic Group confirmed. Payment ID: {signed_txn0.get_txid()}")

        group_id_str = base64.b64encode(txn0.group).decode("utf-8") if txn0.group else None

        return {
            "payment_tx_id": signed_txn0.get_txid(),
            "app_tx_id": signed_txn1.get_txid(),
            "group_id": group_id_str
        }

    except Exception as e:
        logger.error(f"[TRACE:{trace_id}][ALGorand] Transaction failed: {e}")
        raise

def verify_transaction(tx_id: str) -> bool:
    """Verifies that a transaction exists on testnet, is a payment to the platform, and covers API_COST"""
    try:
        load_dotenv()
        algod_address = os.environ.get("ALGOD_ADDRESS")
        algod_token = os.environ.get("ALGOD_TOKEN")
        
        if not algod_address:
            return False
            
        algod_client = algod.AlgodClient(algod_token or "", algod_address)
        
        # Get pending transaction info (since it might just be confirmed)
        txn_info = algod_client.pending_transaction_info(tx_id)
        
        # Or wait for it to be fetched from indexer if it was older, but it should be pending/recently confirmed
        if not txn_info or "txn" not in txn_info:
            return False
            
        txn = txn_info.get("txn", {}).get("txn", {})
        
        # Verify it's a payment transaction
        if txn.get("type", "") != "pay":
            return False
            
        # Verify amount is >= config.API_COST
        if txn.get("amt", 0) < config.API_COST:
            return False
            
        # Verify receiver is our platform address
        # Note: Algorand python sdk decodes addresses, but sometimes the raw API returns base32/64 decoded formats.
        # So we might not strictly evaluate the exact rcv bytes here for MVP if it's too complex, but let's try.
        # Actually `algod_client.pending_transaction_info` returns the base32 string for 'rcv' if wait_for_confirmation uses it.
        # Wait, the dict keys for txn in pending_transaction_info are usually 'rcv' for base32 receiver.
        rcv = txn.get("rcv")
        if rcv != config.RECEIVER_ADDRESS:
            logger.warning(f"Verification failed: Receiver {rcv} != {config.RECEIVER_ADDRESS}")
            return False
            
        return True
    except Exception as e:
        logger.error(f"Transaction verification error: {e}")
        return False
