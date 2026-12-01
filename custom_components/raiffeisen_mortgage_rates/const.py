"""Integration constants."""
DOMAIN = "raiffeisen_mortgage_rates"
API_URL = "https://api.raiffeisen.ch/loan-product-service/v1/products"
CONF_BANKCODE = "bankcode"
CONF_UPDATE_INTERVAL = "update_interval"
DEFAULT_BANKCODE = "1196"
DEFAULT_UPDATE_INTERVAL = 720
MIN_UPDATE_INTERVAL = 60
MAX_UPDATE_INTERVAL = 10080
GROUP_NAMES = {"FIXED": "Festhypothek", "SARON": "SARON", "VARIABLE": "Variabel"}
TYPE_GROUPS = {"FIXED": "FIXED", "SARON": "SARON", "SARONFLEX": "SARON", "VARIABLE": "VARIABLE"}
