# scraper.py - Debug Version
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, quote_plus

def scrape_websites(niche):
    """
    Searches for websites and returns a list of URLs.
    Uses DuckDuckGo as it's more scraper-friendly than Bing/Google.
    """
    urls = []
    
    # Try DuckDuckGo first (no rate limiting, scraper-friendly)
    print("[*] Searching DuckDuckGo...")
    urls = scrape_duckduckgo(niche)
    
    if not urls:
        print("[*] DuckDuckGo found nothing. Trying Bing...")
        urls = scrape_bing(niche)
    
    if not urls:
        print("[*] Bing found nothing. Trying direct niche as URL...")
        # If user entered a direct URL
        if niche.startswith('http'):
            urls = [niche]
        else:
            # Fallback: use some common TLDs
            urls = generate_fallback_urls(niche)
    
    return urls[:20]


def scrape_duckduckgo(niche):
    """
    DuckDuckGo HTML scraping (most reliable for scraping)
    """
    urls = []
    search_query = quote_plus(f"{niche} contact email")
    search_url = f"https://html.duckduckgo.com/html/?q={search_query}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=15)
        print(f"[DEBUG] DuckDuckGo status code: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # DuckDuckGo uses class 'result__a' for result links
            results = soup.find_all('a', class_='result__a')
            print(f"[DEBUG] Found {len(results)} result__a links")
            
            for link in results:
                href = link.get('href', '')
                if href.startswith('http') and not any(x in href for x in ['duckduckgo.com', 'duck.co']):
                    clean_url = href.split('?')[0]
                    urls.append(clean_url)
                    print(f"[DEBUG] Added: {clean_url}")
            
            # Also check for uddg parameter (DuckDuckGo redirect)
            if not urls:
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if '//duckduckgo.com/l/?' in href:
                        try:
                            parsed = urlparse(href)
                            query = parse_qs(parsed.query)
                            if 'uddg' in query:
                                actual_url = query['uddg'][0]
                                urls.append(actual_url)
                                print(f"[DEBUG] Decoded: {actual_url}")
                        except:
                            pass
        
        urls = list(set(urls))
        if urls:
            print(f"[✓] DuckDuckGo found {len(urls)} URLs")
        
    except Exception as e:
        print(f"[!] DuckDuckGo error: {e}")
    
    return urls


def scrape_bing(niche):
    """
    Bing search with better parsing
    """
    urls = []
    search_query = quote_plus(f"{niche} contact")
    search_url = f"https://www.bing.com/search?q={search_query}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=15)
        print(f"[DEBUG] Bing status code: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Debug: Save HTML to file to inspect
            # with open('bing_debug.html', 'w', encoding='utf-8') as f:
            #     f.write(response.text)
            
            # Try multiple Bing selectors
            selectors = [
                ('li', 'b_algo'),
                ('div', 'b_algoheader'),
                ('h2', None),
            ]
            
            for tag, class_name in selectors:
                if class_name:
                    results = soup.find_all(tag, class_=class_name)
                else:
                    results = soup.find_all(tag)
                
                print(f"[DEBUG] Found {len(results)} '{tag}' tags with class '{class_name}'")
                
                for result in results:
                    link = result.find('a', href=True)
                    if link:
                        href = link['href']
                        if href.startswith('http') and 'bing.com' not in href and 'microsoft.com' not in href:
                            urls.append(href.split('?')[0])
                            print(f"[DEBUG] Added: {href}")
                
                if urls:
                    break
            
            urls = list(set(urls))
            if urls:
                print(f"[✓] Bing found {len(urls)} URLs")
        
    except Exception as e:
        print(f"[!] Bing error: {e}")
    
    return urls


def generate_fallback_urls(niche):
    """
    Generate potential URLs from niche keywords as last resort
    """
    print("[*] Generating fallback URLs from niche keywords...")
    
    # Clean the niche
    keywords = niche.lower().replace(' ', '').replace('-', '')
    
    # Common TLDs to try
    tlds = ['.com', '.ca', '.net', '.org', '.io']
    
    urls = []
    for tld in tlds:
        url = f"https://www.{keywords}{tld}"
        urls.append(url)
    
    # Also try hyphenated version
    hyphenated = niche.lower().replace(' ', '-')
    for tld in ['.com', '.ca']:
        url = f"https://www.{hyphenated}{tld}"
        urls.append(url)
    
    print(f"[!] Generated {len(urls)} fallback URLs to try")
    return urls