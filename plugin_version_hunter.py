import requests
import re
import concurrent.futures
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- SETUP ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

TARGETS = [
    "https://go.everphone.com",
    "https://apps.everphone.com"
]

# Jo plugins pichle scan me mile
PLUGINS = [
    "elementor-pro",
    "elementor",
    "jet-engine",
    "jet-elements",
    "jet-menu",
    "jet-tricks",
    "jet-search",
    "ocean-extra",
    "borlabs-cookie",
    "page-links-to",
    "wp-post-views",
    "connect-polylang-elementor"
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

def get_version_from_readme(base_url, plugin_name):
    """
    Method 1: Check readme.txt file directly.
    """
    url = f"{base_url}/wp-content/plugins/{plugin_name}/readme.txt"
    try:
        resp = requests.get(url, headers=headers, verify=False, timeout=5)
        if resp.status_code == 200:
            # Look for 'Stable tag: 1.2.3'
            match = re.search(r"Stable tag:\s?([0-9.]+)", resp.text, re.IGNORECASE)
            if match:
                return match.group(1)
            
            # Sometimes just 'Version: 1.2.3'
            match_v = re.search(r"Version:\s?([0-9.]+)", resp.text, re.IGNORECASE)
            if match_v:
                return match_v.group(1)
    except:
        pass
    return None

def get_version_from_source(base_url, plugin_name):
    """
    Method 2: Check homepage HTML for script/style links with ?ver=
    """
    try:
        resp = requests.get(base_url, headers=headers, verify=False, timeout=10)
        # Search for: /plugins/plugin-name/.*?ver=1.2.3
        pattern = re.compile(rf"/plugins/{plugin_name}/.*?ver=([0-9.]+)")
        match = pattern.search(resp.text)
        if match:
            return match.group(1)
    except:
        pass
    return None

def scan_plugin(target, plugin):
    # Method 1: Readme (More accurate)
    v1 = get_version_from_readme(target, plugin)
    if v1:
        return target, plugin, v1, "Readme"
    
    # Method 2: Source Code (Fallback)
    v2 = get_version_from_source(target, plugin)
    if v2:
        return target, plugin, v2, "Source Code"
        
    return target, plugin, "Unknown", "Failed"

def start_version_hunt():
    print(Fore.CYAN + Style.BRIGHT + """
    =======================================================
       PLUGIN VERSION HUNTER (CVE Mapper)
    =======================================================
    """)

    tasks = []
    for target in TARGETS:
        for plugin in PLUGINS:
            tasks.append((target, plugin))

    print(Fore.YELLOW + f"[*] Extracting versions for {len(PLUGINS)} plugins on {len(TARGETS)} targets...")
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_scan = {executor.submit(scan_plugin, t[0], t[1]): t for t in tasks}
        
        for future in concurrent.futures.as_completed(future_to_scan):
            target, plugin, version, method = future.result()
            
            if version != "Unknown":
                # Version mil gayi!
                print(Fore.GREEN + f"[+] {plugin:<25} : {Fore.WHITE}{Style.BRIGHT}{version:<10} {Fore.BLUE}(via {method})")
                print(Fore.BLACK + Style.DIM + f"    Target: {target}")
            else:
                # Version nahi mili
                # print(Fore.RED + f"[-] {plugin:<25} : Hidden/Protected")
                pass

    print(Fore.CYAN + "\n[*] Version Scan Complete.")
    print(Fore.YELLOW + "[Tip] Note down the versions. Next, we check if any CVE exists for them.")

if __name__ == "__main__":
    start_version_hunt()
