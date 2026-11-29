
"""IP Address Information Tool.

Displays public IPv4 and IPv6 addresses with geolocation, ISP and ASN
details. Also supports domain lookup, TCP connectivity testing,
and reverse DNS lookup.
"""

import requests
import socket

# ---------------------------------------------------------------------------
# API endpoints and configuration
# ---------------------------------------------------------------------------

IPV4_API = "https://api.ipify.org?format=json"
IPV6_API = "https://api6.ipify.org?format=json"
IP_INFO_API = "http://ip-api.com/json/{}"

DEFAULT_TCP_PORT = 443
TCP_TIMEOUT = 5


def get_ip(url):
    """Retrieve the public IP address."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()["ip"]
    except (requests.RequestException, KeyError, ValueError):
        return None


def get_ip_information(ip):
    """Retrieve geolocation and ISP information."""
    try:
        response = requests.get(
            IP_INFO_API.format(ip),
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError):
        return None


def get_domain_ip(domain):
    """Resolve a domain name into an IPv4 address."""
    try:
        results = socket.getaddrinfo(domain, None)

        for result in results:
            ip = result[4][0]

            if ":" not in ip:
                return ip

        return None

    except socket.gaierror:
        return None


def reverse_dns_lookup(ip):
    """Resolve an IP address into a hostname."""
    try:
        result = socket.gethostbyaddr(ip)
        return result[0]

    except (socket.herror, socket.gaierror, OSError):
        return None


def tcp_connectivity_test(host, port, timeout=TCP_TIMEOUT):
    """Test whether a TCP connection can be established."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, "Connection established."

    except socket.gaierror:
        return False, "Unable to resolve host."

    except socket.timeout:
        return False, "Connection timed out."

    except ConnectionRefusedError:
        return False, "Connection refused."

    except OSError as e:
        return False, f"Connection failed: {e}"


def display_tcp_test(host, port):
    """Display the result of a TCP connectivity test."""
    success, message = tcp_connectivity_test(host, port)

    print(f"\nTCP Connectivity Test: {host}")
    print(f"Port: {port}")
    print(f"Status: {'SUCCESS' if success else 'FAILED'}")
    print(message)


def display_information(ip, version):
    """Display information for an IP address."""

    print(f"\n===== {version} INFORMATION =====")

    if not ip:
        print(f"{version} address unavailable.")
        return

    print(f"IP Address: {ip}")

    info = get_ip_information(ip)

    if not info or info.get("status") != "success":
        print("Additional information unavailable.")
        return

    print(f"Country: {info.get('country', 'N/A')}")
    print(f"Country Code: {info.get('countryCode', 'N/A')}")
    print(f"City: {info.get('city', 'N/A')}")
    print(f"Region: {info.get('regionName', 'N/A')}")
    print(f"ISP: {info.get('isp', 'N/A')}")
    print(f"ASN: {info.get('as', 'N/A')}")
    print(f"Latitude: {info.get('lat', 'N/A')}")
    print(f"Longitude: {info.get('lon', 'N/A')}")


def main():
    """Run the IP Address Information Tool."""

    print("====================================")
    print("       IP ADDRESS INFORMATION")
    print("====================================")

    print("[1] Get Public IP Information")
    print("[2] Search Using Domain Name")
    print("[3] TCP Connectivity Test")
    print("[4] Reverse DNS Lookup")
    print("[5] Exit")

    choice = input("\nEnter your choice: ").strip()

    # OPTION 1: Public IP information
    if choice == "1":

        ipv4 = get_ip(IPV4_API)
        ipv6 = get_ip(IPV6_API)

        display_information(ipv4, "IPv4")
        display_information(ipv6, "IPv6")

    # OPTION 2: Domain lookup
    elif choice == "2":

        domain = input("Enter domain name: ").strip()

        ip = get_domain_ip(domain)

        if ip:
            print(f"\nDomain: {domain}")
            print(f"Resolved IP Address: {ip}")

            display_information(ip, "Domain")

        else:
            print("Unable to resolve domain.")

    # OPTION 3: TCP connectivity test
    elif choice == "3":

        host = input("Enter domain name or IP address: ").strip()

        port_input = input(
            f"Enter port (default {DEFAULT_TCP_PORT}): "
        ).strip()

        if not host:
            print("No host entered.")

        else:
            if port_input == "":
                port = DEFAULT_TCP_PORT

            elif port_input.isdigit() and 1 <= int(port_input) <= 65535:
                port = int(port_input)

            else:
                port = None

            if port is None:
                print("Invalid port. Enter a number from 1 to 65535.")

            else:
                display_tcp_test(host, port)

    # OPTION 4: Reverse DNS lookup
    elif choice == "4":

        ip = input("Enter IP address: ").strip()

        hostname = reverse_dns_lookup(ip)

        if hostname:
            print(f"\nIP Address: {ip}")
            print(f"Resolved Hostname: {hostname}")

        else:
            print("Unable to resolve IP address.")

    # OPTION 5: Exit
    elif choice == "5":
        print("Exiting application.")

    else:
        print("Invalid choice.")

    print("\n====================================")
    print("          END OF REPORT")
    print("====================================")


if __name__ == "__main__":
    main()
