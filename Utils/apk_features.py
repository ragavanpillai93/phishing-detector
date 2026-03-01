from androguard.misc import AnalyzeAPK

# List of dangerous permissions (simplified)
DANGEROUS_PERMISSIONS = [
    "SEND_SMS",
    "READ_SMS",
    "RECEIVE_SMS",
    "READ_CONTACTS",
    "WRITE_CONTACTS",
    "RECORD_AUDIO",
    "READ_CALL_LOG"
]

def extract_apk_features(file_path):
    """
    Extracts static permission-based features from APK
    Returns list of features
    """

    a, d, dx = AnalyzeAPK(file_path)

    permissions = a.get_permissions()

    # 1. Total permissions
    total_permissions = len(permissions)

    # 2. Dangerous permissions count
    dangerous_count = 0
    for perm in permissions:
        for dangerous in DANGEROUS_PERMISSIONS:
            if dangerous in perm:
                dangerous_count += 1

    # 3. SMS permission present
    has_sms = 1 if any("SMS" in perm for perm in permissions) else 0

    # 4. Internet permission present
    has_internet = 1 if any("INTERNET" in perm for perm in permissions) else 0

    return [
        total_permissions,
        dangerous_count,
        has_sms,
        has_internet
    ]