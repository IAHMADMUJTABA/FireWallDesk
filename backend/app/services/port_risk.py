high_ports = [22, 23, 445, 3306, 3389, 5432, 6379]
medium_ports = [21, 25, 53, 110, 143]
low_ports = [80, 443, 8000, 8080, 8443]
def get_risk(port):
    if port in high_ports:
        return "high"
    elif port in low_ports:
        return "low"
    elif port in medium_ports:
        return "medium"
    else:
        return "medium"