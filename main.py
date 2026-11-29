"""IP Address Information Tool.

Displays the computer's current public IPv4 and IPv6 addresses together with
geolocation, ISP and ASN details. Can also look up a domain name and test
TCP connectivity to a host and port.

How it works:
    1. ipify returns the public IPv4 / IPv6 address (get_ip).
    2. ip-api.com returns details about that address (get_ip_information).
    3. display_information prints one formatted section per IP version.
    4. tcp_connectivity_test tries to open a TCP connection to host:port.

Setup and run:
    pip install -r requirements.txt
    python main.py

To continue the project, see the README for where to add features.
"""

import requests
import socket

# ---------------------------------------------------------------------------
# API endpoints
# To switch providers, change these constants (and the field names read in
# display_information if the new API uses different JSON keys).
# ---------------------------------------------------------------------------
IPV4_API = "https://api.ipify.org?format=json"    # returns {"ip": "<IPv4>"}
IPV6_API = "https://api6.ipify.org?format=json"   # returns {"ip": "<IPv6>"}; fails on IPv4-only networks
IP_INFO_API = "http://ip-api.com/json/{}"         # {} is replaced with the IP address

DEFAULT_TCP_PORT = 443    # HTTPS, used when the user presses Enter without a port
TCP_TIMEOUT = 5           # seconds to wait before giving up on a connection


def get_ip(url):
    """Retrieve the public IP address.

    Args:
        url (str): ipify endpoint to query (IPV4_API or IPV6_API).

    Returns:
        str | None: the IP address, or None if the request failed
        (no connection, timeout, HTTP error, or no IPv6 on this network).
    """
    try:
        # timeout stops the program from hanging if the API never answers
        response = requests.get(url, timeout=10)
        # raise an exception for HTTP errors such as 404 or 429
        response.raise_for_status()
        return response.json()["ip"]
    except requests.RequestException:
        # Return None instead of crashing; display_information reports it
        return None


def get_ip_information(ip):
    """Retrieve geolocation and ISP information.

    Args:
        ip (str): the IPv4 or IPv6 address to look up.

    Returns:
        dict | None: parsed JSON from ip-api.com, or None if the lookup failed
        (for example, when the free-tier rate limit is reached).
    """
    try:
        response = requests.get(
            IP_INFO_API.format(ip),
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        # Remove this line if you don't want debug output
        print(f"[debug] Lookup failed: {e}")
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


def tcp_connectivity_test(host, port, timeout=TCP_TIMEOUT):
    """Try to open a TCP connection to a host and port.

    Args:
        host (str): domain name or IP address to connect to.
        port (int): TCP port number (for example 80 or 443).
        timeout (int | float): seconds to wait before giving up.

    Returns:
        tuple[bool, str]: (success, message describing the result).
    """
    try:
        # The with-block closes the connection right after the test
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
    """Run a TCP connectivity test and print the result.

    Args:
        host (str): domain name or IP address to test.
        port (int): TCP port number to test.
    """
    success, message = tcp_connectivity_test(host, port)

    print(f"\nTCP Connectivity Test: {host}")
    print(f"Port: {port}")
    print(f"Status: {'SUCCESS' if success else 'FAILED'}")
    print(message)


def display_information(ip, version):
    """Display information for an IP address.

    Args:
        ip (str | None): address returned by get_ip, or None if unavailable.
        version (str): label for the report heading, "IPv4" or "IPv6".
    """

    print(f"\n===== {version} INFORMATION =====")

    # Case 1: the address itself could not be retrieved
    if not ip:
        print(f"{version} address unavailable.")
        return

    print(f"IP Address: {ip}")

    info = get_ip_information(ip)

    # Case 2: we have the address but the detail lookup failed.
    # ip-api.com can return HTTP 200 with {"status": "fail"} (for example
    # for private or reserved IPs), so the status field is checked too.
    if not info or info.get("status") != "success":
        print("Additional information unavailable.")
        return

    # .get() with "N/A" keeps the report working if the API omits a field.
    # To show a new field, add one print line here using its JSON key.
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
    print("[4] Exit")

    choice = input("\nEnter your choice: ")

    # OPTION 1: Original IPv4 and IPv6 functionality
    if choice == "1":

        ipv4 = get_ip(IPV4_API)
        ipv6 = get_ip(IPV6_API)

        display_information(ipv4, "IPv4")
        display_information(ipv6, "IPv6")

    # OPTION 2: Domain lookup functionality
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
            # Blank input falls back to the default port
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

    # OPTION 4: Exit
    elif choice == "4":
        print("Exiting application.")

    else:
        print("Invalid choice.")

    print("\n====================================")
    print("          END OF REPORT")
    print("====================================")


# Only run main() when executed directly (python main.py),
# not when imported by another module or by tests.
if __name__ == "__main__":
    main()
