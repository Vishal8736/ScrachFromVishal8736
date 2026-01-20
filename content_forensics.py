import requests
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

# Targets jo pehle vulnerable dikh rahe they
SUSPECTS = [
    "https://go.everphone.com/.git/HEAD",
    "https://go.everphone.com/.env",
    "https://go.everphone.com/robots.txt"
]

def inspect_content():
    print(Fore.CYAN + Style.BRIGHT + """
    =======================================================
       FORENSIC CONTENT INSPECTOR (Visual Verification)
    =======================================================
    """)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for url in SUSPECTS:
        print(Fore.YELLOW + f"\n[*] Fetching: {url}")
        try:
            resp = requests.get(url, headers=headers, verify=False, timeout=10)
            
            print(Fore.WHITE + f"    Status Code: {resp.status_code}")
            print(Fore.WHITE + f"    Content Type: {resp.headers.get('Content-Type', 'Unknown')}")
            print(Fore.WHITE + "    --- PREVIEW (First 300 chars) ---")
            
            # Content ko clean dikhane ke liye
            content_preview = resp.text[:300].replace("\n", " ")
            
            if "<html" in content_preview.lower() or "<body" in content_preview.lower():
                print(Fore.RED + f"    {content_preview}...")
                print(Fore.RED + Style.BRIGHT + "    [!] CONCLUSION: False Positive (It's an HTML Error Page)")
            elif "ref: refs/" in content_preview:
                print(Fore.GREEN + f"    {content_preview}...")
                print(Fore.GREEN + Style.BRIGHT + "    [!!!] CONCLUSION: REAL GIT REPO FOUND! (Jackpot)")
            elif "DB_" in content_preview or "APP_" in content_preview:
                print(Fore.GREEN + f"    {content_preview}...")
                print(Fore.GREEN + Style.BRIGHT + "    [!!!] CONCLUSION: REAL ENV FILE FOUND! (Credentials Inside)")
            else:
                print(Fore.BLUE + f"    {content_preview}...")
                print(Fore.BLUE + "    [?] CONCLUSION: Unknown Content (Manual Check Needed)")
                
        except Exception as e:
            print(Fore.RED + f"    Error: {e}")

if __name__ == "__main__":
    inspect_content()
