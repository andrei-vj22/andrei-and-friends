"""IP Address Information Tool.

Displays the computer's current public IPv4 and IPv6 addresses together with
geolocation, ISP and ASN details.

How it works:
    1. ipify returns the public IPv4 / IPv6 address (get_ip).
    2. ipapi.co returns details about that address (get_ip_information).
    3. display_information prints one formatted section per IP version.

Setup and run:
    pip install -r requirements.txt
    python main.py

To continue the project, see the README for where to add features.
"""

import requests
import socket

#testing
# ---------------------------------------------------------------------------
# API endpoints
# To switch providers, change these constants (and the field names read in
# display_information if the new API uses different JSON keys).
# ---------------------------------------------------------------------------
IPV4_API = "https://api.ipify.org?format=json"    # returns {"ip": "<IPv4>"}
IPV6_API = "https://api6.ipify.org?format=json"   # returns {"ip": "<IPv6>"}; fails on IPv4-only networks
IP_INFO_API = "https://ipapi.co/{}/json/"         # {} is replaced with the IP address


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
        dict | None: parsed JSON from ipapi.co, or None if the lookup failed
        (for example, when the free-tier rate limit is reached).
    """
    try:
        response = requests.get(
            IP_INFO_API.format(ip), timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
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
    """Resolve an IP address into a domain/hostname."""

    try:
        result = socket.gethostbyaddr(ip)
        return result[0]

    except (socket.herror, socket.gaierror):
        return None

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

    # Case 2: we have the address but the detail lookup failed
    if not info:
        print("Additional information unavailable.")
        return

    # .get() with "N/A" keeps the report working if the API omits a field.
    # To show a new field, add one print line here using its JSON key.
    print(f"Country: {info.get('country_name', 'N/A')}")
    print(f"Country Code: {info.get('country_code', 'N/A')}")
    print(f"City: {info.get('city', 'N/A')}")
    print(f"Region: {info.get('region', 'N/A')}")
    print(f"ISP: {info.get('org', 'N/A')}")
    print(f"ASN: {info.get('asn', 'N/A')}")
    print(f"Latitude: {info.get('latitude', 'N/A')}")
    print(f"Longitude: {info.get('longitude', 'N/A')}")


def main():
    """Run the IP Address Information Tool."""

    print("====================================")
    print("       IP ADDRESS INFORMATION")
    print("====================================")

    print("[1] Get Public IP Information")
    print("[2] Search Using Domain Name")
    print("[3] Reverse DNS Lookup")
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

    # OPTION 3: Reverse DNS Lookup
    elif choice == "3":

        ip = input("Enter IP address: ").strip()

        hostname = reverse_dns_lookup(ip)

        if hostname:
            print(f"\nIP Address: {ip}")
            print(f"Resolved Hostname: {hostname}")

        else:
            print("Unable to resolve IP address.")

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