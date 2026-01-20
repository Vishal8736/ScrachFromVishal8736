import requests
import concurrent.futures
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- CONFIG ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

# Jo subdomains humne dhoonde hain
TARGETS = [
    "apps.everphone.com",
    "go.everphone.com",
    "status.everphone.com"
]

# Common Vulnerable Paths
PATHS = [
    "/xmlrpc.php",           # Bruteforce Entry
    "/wp-login.php",         # Admin Login
    "/robots.txt",           # Hidden Paths info
    "/.git/HEAD",            # Source Code Leak (CRITICAL)
    "/.env",                 # Environment Keys Leak (CRITICAL)
    "/api/doc",              # API Documentation
    "/server-status"         # Apache/Nginx Status Info
]

USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)"

def scan_target(domain, path):
    url = f"https://{domain}{path}"
    try:
        # Timeout kam rakha hai taaki speed tez rahe
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, verify=False, timeout=5)
        
        status = resp.status_code
        size = len(resp.content)
        
        # --- ANALYSIS LOGIC ---
        
        # 1. XML-RPC Found (Method Not Allowed 405 means file exists!)
        if "xmlrpc.php" in path and status == 405:
            return Fore.GREEN + Style.BRIGHT + f"[+] VULNERABLE ENDPOINT: {url} (Status: 405 - File Exists!)"
            
        # 2. Login Page Found
        if "wp-login.php" in path and status == 200 and "login" in resp.text.lower():
             return Fore.GREEN + f"[+] LOGIN EXPOSED: {url}"

        # 3. Git/Env Leak (Critical)
        if (".git" in path or ".env" in path) and status == 200:
             return Fore.RED + Style.BRIGHT + f"[!!!] CRITICAL LEAK: {url} (Source Code/Keys Exposed!)"

        # 4. Robots.txt (Information)
        if "robots.txt" in path and status == 200:
             return Fore.BLUE + f"[*] Robots Found: {url} (Check manually for hidden paths)"

        # 5. API Docs
        if status == 200 and ("swagger" in resp.text.lower() or "api" in resp.text.lower()):
            return Fore.YELLOW + f"[+] API Docs Found: {url}"

        # Default: Ignore 404/403 to keep output clean
        return None

    except Exception as e:
        return None

def start_vector_scan():
    print(Fore.CYAN + Style.BRIGHT + f"""
    =======================================================
       SUBDOMAIN VECTOR SHIFTER (Hunting Weak Points)
       Targets: {len(TARGETS)} Subdomains
    =======================================================
    """)

    tasks = []
    # Create all combinations of Domain + Path
    for domain in TARGETS:
        for path in PATHS:
            tasks.append((domain, path))

    print(Fore.YELLOW + f"[*] Launching {len(tasks)} precision probes...")
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_scan = {executor.submit(scan_target, t[0], t[1]): t for t in tasks}
        
        for future in concurrent.futures.as_completed(future_to_scan):
            result = future.result()
            if result:
                print(result)

    print(Fore.CYAN + "\n[*] Vector Scan Complete.")

if __name__ == "__main__":
    start_vector_scan()
