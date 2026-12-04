"""[A] Port risk tag: a small list we wrote ourselves (app does not 'know' risk)."""
HIGH = {22, 23, 445, 3306, 3389, 5432, 6379, 27017}
MEDIUM = {21, 25, 110, 143, 53}
LOW = {80, 443, 8000, 8080, 8443}


def get_risk(port: int) -> str:
    if port in HIGH:
        return "high"
    if port in LOW:
        return "low"
    return "medium"      # medium also covers unknown ports
