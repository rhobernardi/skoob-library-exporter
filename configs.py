import logging

# --- LOG CONFIGURATION ---
RESET = "\033[0m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
GRAY = "\033[90m"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%M-%d %H:%M:%S"
)

logging.addLevelName(logging.INFO, f"{BLUE}[INFO]{RESET}")
logging.addLevelName(logging.WARNING, f"{YELLOW}[WARNING]{RESET}")
logging.addLevelName(logging.ERROR, f"{RED}[ERROR]{RESET}")
logging.addLevelName(logging.DEBUG, f"{GRAY}[DEBUG]{RESET}")
logging.addLevelName(logging.CRITICAL, f"{RED}[CRITICAL]{RESET}")
