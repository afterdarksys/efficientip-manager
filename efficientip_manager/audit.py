import logging
import logging.handlers
import os
import getpass
import platform
import sys
from datetime import datetime

# Setup Audit Logger
def setup_audit_logging(log_file="audit.log", syslog_address=None):
    logger = logging.getLogger("eip_audit")
    logger.setLevel(logging.INFO)
    
    # Formatter: Timestamp | User | Host | Command | Details
    formatter = logging.Formatter('%(asctime)s | %(user)s | %(host)s | %(message)s')
    
    # File Handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Syslog Handler (Optional for centralized logging)
    if syslog_address:
        syslog_handler = logging.handlers.SysLogHandler(address=syslog_address)
        syslog_handler.setFormatter(formatter)
        logger.addHandler(syslog_handler)

    return logger

def log_action(action, details=""):
    logger = logging.getLogger("eip_audit")
    extra = {
        'user': getpass.getuser(),
        'host': platform.node()
    }
    logger.info(f"{action} : {details}", extra=extra)

def get_credentials():
    """
    Securely retrieve credentials from Environment Variables.
    Compliant with CIS benchmarks to avoid hardcoded credentials.
    """
    host = os.getenv("EIP_HOST")
    user = os.getenv("EIP_USER")
    password = os.getenv("EIP_PASSWORD")
    
    # Default verification to True
    verify_ssl = os.getenv("EIP_VERIFY_SSL", "true").lower() == "true"

    if not all([host, user, password]):
        raise ValueError("Missing credentials. Please set EIP_HOST, EIP_USER, and EIP_PASSWORD environment variables.")
    
    return host, user, password, verify_ssl
