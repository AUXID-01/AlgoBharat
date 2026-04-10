import logging

# [CONFIG] Loaded system configuration
# Receiver Address for the platform
RECEIVER_ADDRESS = "AMSUHPN5QLKANCA7P2ANC6BK4WK5BK3YNUJZMUDXHFG4YFZ3RHMMJ367JA"

# Transaction cost in microAlgos
API_COST = 1000

# Network and budget limits
NETWORK = "testnet"
MAX_BUDGET = 5000

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("config")
logger.info("[CONFIG] Loaded system configuration")
