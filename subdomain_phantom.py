import requests
import concurrent.futures
import json
import sys
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- SETUP ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

TARGET_DOMAIN = "everphone.com"
THREADS = 10

def print_banner():
    print(Fore.CYAN + Style.BRIGHT + f"""
    =======================================================
       OMNI-SPECTRAL SUBDOMAIN PHANTOM (Passive Recon)
       Targeting: *.{TARGET_DOMAIN}
    =======================================================
    """)

def get_subdomains_passive():
    """
    Uses crt.sh (Certificate Transparency) to find subdomains 
    WITHOUT touching the target server. 100% Stealth.
    """
    print(Fore.YELLOW + "[*] Querying Certificate Transparency Logs (Stealth Mode)...")
    
    url = f"https://crt.sh/?q=%.{TARGET_DOMAIN}&output=json"
    
    try:
        # User-Agent lagana zaroori hai taki crt.sh block na kare
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        resp = requests.get(url, headers=headers, timeout=20)
        
        if resp.status_code != 200:
            print(Fore.RED + f"[-] Error fetching data from crt.sh: {resp.status_code}")
            return []
            
        data = resp.json()
        
        # Filter unique domains
        subdomains = set()
        for entry in data:
            name = entry['name_value']
            # Remove wildcards and split multi-line entries
            if "\n" in name:
                parts = name.split("\n")
                for part in parts:
                    if "*" not in part: subdomains.add(part)
            else:
                if "*" not in name: subdomains.add(name)
                
        print(Fore.GREEN + f"[+] Found {len(subdomains)} unique subdomains from history.")
        return list(subdomains)

    except Exception as e:
        print(Fore.RED + f"[-] Error: {e}")
        return []

def probe_subdomain(subdomain):
    """
    Checks if the subdomain is alive and exposes server info.
    """
    url = f"https://{subdomain}"
    try:
        # Fast HEAD request
        resp = requests.head(url, verify=False, timeout=5, allow_redirects=True)
        
        # Analyze Headers for Technology
        server = resp.headers.get('Server', 'Unknown')
        powered = resp.headers.get('X-Powered-By', '')
        
        status_color = Fore.GREEN if resp.status_code == 200 else Fore.BLUE
        
        info = f"{status_color}[+] ALIVE: {subdomain} | Status: {resp.status_code}"
        
        if "nginx" in server.lower() or "apache" in server.lower():
             info += f" | Server: {server}"
        
        # Return interesting data
        return info
        
    except requests.exceptions.RequestException:
        # If https fails, try http
        try:
            url_http = f"http://{subdomain}"
            resp = requests.head(url_http, verify=False, timeout=5)
            return f"{Fore.YELLOW}[+] ALIVE (HTTP): {subdomain} | Status: {resp.status_code}"
        except:
            return None

def start_phantom_scan():
    print_banner()
    
    # Phase 1: Passive Recon
    subs = get_subdomains_passive()
    
    if not subs:
        print(Fore.RED + "[-] No subdomains found. Exiting.")
        return

    # Phase 2: Active Probing
    print(Fore.CYAN + f"\n[*] Probing {len(subs)} subdomains for weak points...")
    print(Fore.WHITE + "-------------------------------------------------------")
    
    alive_count = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=THREADS) as executor:
        future_to_url = {executor.submit(probe_subdomain, sub): sub for sub in subs}
        
        for future in concurrent.futures.as_completed(future_to_url):
            result = future.result()
            if result:
                print(result)
                alive_count += 1

    print(Fore.CYAN + "\n[*] Scan Complete.")
    print(Fore.WHITE + f"    Total Alive Subdomains: {alive_count}")
    
    if alive_count > 0:
        print(Fore.YELLOW + "\n[Tip] Now try the previous attacks (XML-RPC/Host Header) on the 'Dev' or 'Staging' subdomains found above.")

if __name__ == "__main__":
    start_phantom_scan()
