# main.py
from scraper import scrape_websites
from email_extractor import extract_emails
from utils import save_emails_to_csv
from tqdm import tqdm
import time

def main():
    print("=== NicheReach - Smart Email Hunter ===")
    niche = input("Enter your niche or website URL: ").strip()
    
    if not niche:
        print("Error: Please enter a niche or URL")
        return
    
    print(f"\n[+] Searching for relevant websites related to '{niche}'...")
    urls = scrape_websites(niche)
    
    if not urls:
        print("\n[!] No websites found. Try another niche or keyword.")
        print("Tips:")
        print("  - Try a more specific niche (e.g., 'Toronto real estate agents')")
        print("  - Try entering a direct URL (e.g., 'https://example.com')")
        print("  - Check your internet connection")
        return
    
    all_emails = set()
    print(f"\n[+] Found {len(urls)} potential websites.")
    print("[+] Extracting emails...\n")
    
    # Show the URLs we're scanning
    print("Websites to scan:")
    for i, url in enumerate(urls[:10], 1):
        print(f"  {i}. {url}")
    if len(urls) > 10:
        print(f"  ... and {len(urls) - 10} more")
    print()
    
    successful_scans = 0
    failed_scans = 0
    
    for url in tqdm(urls, desc="Scanning", ncols=80):
        try:
            emails = extract_emails(url)
            if emails:
                all_emails.update(emails)
                successful_scans += 1
                tqdm.write(f"  ✓ {url} - Found {len(emails)} email(s)")
            else:
                failed_scans += 1
            
            # Be polite - add small delay between requests
            time.sleep(0.5)
            
        except Exception as e:
            failed_scans += 1
            tqdm.write(f"  ✗ {url} - Error: {str(e)[:50]}")
    
    print(f"\n{'='*60}")
    print(f"✅ Extraction completed!")
    print(f"   Successfully scanned: {successful_scans}/{len(urls)} sites")
    print(f"   Found: {len(all_emails)} unique email(s)")
    print(f"{'='*60}\n")
    
    if all_emails:
        save_emails_to_csv(all_emails, "data/niche_emails.csv")
        print("📂 Results saved in 'data/niche_emails.csv'")
        print("\nEmails found:")
        for email in sorted(all_emails):
            print(f"  • {email}")
    else:
        print("❌ No emails found.")
        print("\nPossible reasons:")
        print("  - Websites don't have publicly visible emails")
        print("  - Emails are behind forms or JavaScript")
        print("  - Websites are blocking automated access")
        print("\nSuggestions:")
        print("  - Try different keywords")
        print("  - Try direct website URLs where you know emails exist")
        print("  - Some sites use contact forms instead of showing emails")

if __name__ == "__main__":
    main()