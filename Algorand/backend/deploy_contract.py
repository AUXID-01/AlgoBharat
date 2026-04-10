import os
import base64
from algosdk import account, mnemonic, transaction
from algosdk.v2client import algod
from dotenv import load_dotenv
from pyteal import compileTeal, Mode
import contract

def deploy_app():
    load_dotenv()
    algod_address = os.environ.get("ALGOD_ADDRESS")
    algod_token = os.environ.get("ALGOD_TOKEN")
    wallet_mnemonic = os.environ.get("WALLET_MNEMONIC")

    algod_client = algod.AlgodClient(algod_token or "", algod_address)
    private_key = mnemonic.to_private_key(wallet_mnemonic)
    sender_address = account.address_from_private_key(private_key)

    print("Compiling PyTeal to TEAL...")
    approval_teal_src = compileTeal(contract.approval_program(), Mode.Application, version=8)
    clear_teal_src = compileTeal(contract.clear_program(), Mode.Application, version=8)

    # Compile TEAL strings using Algorand node
    approval_result = algod_client.compile(approval_teal_src)
    clear_result = algod_client.compile(clear_teal_src)

    approval_bytes = base64.b64decode(approval_result['result'])
    clear_bytes = base64.b64decode(clear_result['result'])

    # Application Creation Txn
    params = algod_client.suggested_params()
    txn = transaction.ApplicationCreateTxn(
        sender=sender_address,
        sp=params,
        on_complete=transaction.OnComplete.NoOpOC,
        approval_program=approval_bytes,
        clear_program=clear_bytes,
        global_schema=transaction.StateSchema(num_uints=0, num_byte_slices=0),
        local_schema=transaction.StateSchema(num_uints=0, num_byte_slices=0)
    )

    signed_txn = txn.sign(private_key)
    print(f"Deploying contract...")
    tx_id = algod_client.send_transaction(signed_txn)
    print(f"Wait for confirmation, tx_id: {tx_id}")
    
    confirmed_txn = transaction.wait_for_confirmation(algod_client, tx_id, 4)
    app_id = confirmed_txn["application-index"]
    
    print("=" * 40)
    print("✅ DEPLOYMENT SUCCESSFUL!")
    print(f"✅ APP_ID: {app_id}")
    print("=" * 40)
    print(f"🔥 ACTION REQUIRED: Replace APP_ID in config.py with {app_id}")

if __name__ == "__main__":
    deploy_app()
