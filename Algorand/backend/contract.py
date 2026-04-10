from pyteal import *

def approval_program():
    # Use centralized platform receiver
    receiver_address = Addr("AMSUHPN5QLKANCA7P2ANC6BK4WK5BK3YNUJZMUDXHFG4YFZ3RHMMJ367JA")
    
    # 1. Group Constraints Validation
    validate_group = And(
        Global.group_size() == Int(2),
        Gtxn[0].type_enum() == TxnType.Payment,
        Gtxn[0].receiver() == receiver_address,
        Gtxn[0].amount() >= Int(1000)
    )

    # 2. Extract Consent Hash and log it
    # We log the consent hash (app_args[0]) and purpose (app_args[1])
    log_consent = Seq([
        Log(Txn.application_args[0]),
        Log(Txn.application_args[1]),
        Approve()
    ])

    return Cond(
        [Txn.application_id() == Int(0), Approve()], # Allow initial deployment
        [Txn.on_completion() == OnComplete.UpdateApplication, Reject()], # Disallow updates
        [Txn.on_completion() == OnComplete.DeleteApplication, Reject()], # Disallow deletion
        [Txn.on_completion() == OnComplete.NoOp, Seq([Assert(validate_group), log_consent])]
    )

def clear_program():
    return Approve()
