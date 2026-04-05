from algosdk import account, mnemonic

# Generate new account
private_key, address = account.generate_account()

# Convert to 25-word mnemonic
mn = mnemonic.from_private_key(private_key)

print("\n=== SAVE THIS SAFELY ===")
print("Address:", address)
print("Mnemonic:", mn)