import re

# List of suspicious keywords
SUSPICIOUS_WORDS = [
    "login", "verify", "secure", "update",
    "bank", "account", "confirm", "password"
]

def extract_url_features(url):
    """
    Extracts numerical features from a URL
    Returns list of features
    """

    # 1. URL Length
    url_length = len(url)

    # 2. Dot Count
    dot_count = url.count('.')

    # 3. HTTPS Usage
    has_https = 1 if url.startswith("https") else 0

    # 4. IP Address Presence
    ip_pattern = r'\d+\.\d+\.\d+\.\d+'
    has_ip = 1 if re.search(ip_pattern, url) else 0

    # 5. Suspicious Words Count
    suspicious_count = 0
    for word in SUSPICIOUS_WORDS:
        if word in url.lower():
            suspicious_count += 1

    return [
        url_length,
        dot_count,
        has_https,
        has_ip,
        suspicious_count
    ]