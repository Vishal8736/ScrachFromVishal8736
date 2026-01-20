import requests
import re
from bs4 import BeautifulSoup
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- SETUP ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

TARGETS = [
    "https://go.everphone.com",
    "https://apps.everphone.com"
]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

def get_headers():
    return {"User-Agent": USER_AGENT}

def analyze_robots(base_url):
    print(Fore.YELLOW + f"[*] Fetching Robots.txt for: {base_url}")
    try:
        url = f"{base_url}/robots.txt"
        resp = requests.get(url, headers=get_headers(), verify=False, timeout=10)
        
        if resp.status_code == 200 and "User-agent" in resp.text:
            print(Fore.GREEN + f"    [+] Robots.txt Found!")
            
            # Disallow paths extract karna
            paths = re.findall(r"Disallow: (.*)", resp.text)
            interesting_paths = []
            
            for p in paths:
                p = p.strip()
                if p and p != "/":
                    print(Fore.WHITE + f"        -> Hidden Path: {p}")
                    interesting_paths.append(p)
            
            # Check if these hidden paths are accessible
            if interesting_paths:
                print(Fore.CYAN + "    [*] Probing Hidden Paths...")
                for p in interesting_paths:
                    full_url = base_url + p
                    check_path(full_url)
        else:
            print(Fore.RED + "    [-] No valid robots.txt found.")

    except Exception as e:
        print(Fore.RED + f"    Error: {e}")

def check_path(url):
    try:
        resp = requests.head(url, headers=get_headers(), verify=False, timeout=5)
        if resp.status_code == 200:
             print(Fore.GREEN + Style.BRIGHT + f"        [!!!] EXPOSED: {url} (Status: 200)")
        elif resp.status_code == 403:
             print(Fore.BLUE + f"        [.] Protected: {url} (Status: 403)")
        elif resp.status_code == 401:
             print(Fore.YELLOW + f"        [?] Login Required: {url} (Status: 401)")
    except:
        pass

def passive_plugin_scan(base_url):
    """
    Scans the HTML source code to find plugins without brute-forcing.
    Stealth Level: High
    """
    print(Fore.YELLOW + f"\n[*] Passive Plugin Scan for: {base_url}")
    try:
        resp = requests.get(base_url, headers=get_headers(), verify=False, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Regex to find /wp-content/plugins/NAME/
        html = str(soup)
        plugins = set(re.findall(r"wp-content/plugins/([^/]+)/", html))
        
        # Themes dhoondna
        themes = set(re.findall(r"wp-content/themes/([^/]+)/", html))
        
        if plugins:
            print(Fore.GREEN + f"    [+] Detected {len(plugins)} Plugins:")
            for p in plugins:
                print(Fore.WHITE + f"        - {p}")
        else:
            print(Fore.BLUE + "    [-] No plugins visible in source code.")

        if themes:
            print(Fore.GREEN + f"    [+] Detected Theme: {', '.join(themes)}")

    except Exception as e:
        print(Fore.RED + f"    Error: {e}")

def start_recon():
    print(Fore.CYAN + Style.BRIGHT + """
    =======================================================
       RECON MASTER (Hidden Paths & Plugin Detector)
    =======================================================
    """)
    
    for target in TARGETS:
        print(Fore.WHITE + "\n" + "-"*50)
        analyze_robots(target)
        passive_plugin_scan(target)

    print(Fore.CYAN + "\n[*] Recon Complete.")

if __name__ == "__main__":
    start_recon()
