# email_extractor.py
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def extract_emails(url):
    """
    Extracts email addresses from a given webpage URL and its likely subpages.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    emails = set()
    
    # Better email regex (excludes common false positives like image extensions)
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
    
    # Exclude common false positives
    exclude_patterns = [
        r'\.png@', r'\.jpg@', r'\.gif@', r'\.svg@',
        r'@2x\.', r'@3x\.', r'sentry\.', r'example\.com'
    ]
    
    def is_valid_email(email):
        """Filter out common false positives"""
        email = email.lower()
        
        # Exclude image-related and common placeholder emails
        for pattern in exclude_patterns:
            if re.search(pattern, email):
                return False
        
        # Exclude very generic/spam trap emails
        if email in ['info@info.com', 'admin@admin.com', 'test@test.com']:
            return False
            
        return True
    
    def get_page_emails(page_url):
        """Fetch and extract emails from a single page."""
        try:
            response = requests.get(page_url, headers=headers, timeout=15, allow_redirects=True)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            return set()
        
        soup = BeautifulSoup(response.text, "html.parser")
        page_emails = set()
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Extract from text
        text = soup.get_text()
        found = re.findall(email_pattern, text)
        page_emails.update([e.lower() for e in found if is_valid_email(e)])
        
        # Extract from mailto links
        for link in soup.find_all("a", href=True):
            if link["href"].startswith("mailto:"):
                email = link["href"].replace("mailto:", "").split("?")[0].lower()
                if is_valid_email(email):
                    page_emails.add(email)
        
        # Check meta tags (sometimes emails are in meta descriptions)
        for meta in soup.find_all("meta"):
            content = meta.get("content", "")
            found = re.findall(email_pattern, content)
            page_emails.update([e.lower() for e in found if is_valid_email(e)])
        
        return page_emails
    
    # Extract from main page
    try:
        emails |= get_page_emails(url)
    except Exception as e:
        pass
    
    # Try common contact subpages
    common_paths = [
        "/contact", "/contact-us", "/contactus", "/about", "/about-us", 
        "/team", "/info", "/support", "/reach-us", "/get-in-touch"
    ]
    
    parsed_url = urlparse(url)
    domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
    
    for path in common_paths:
        try:
            sub_url = urljoin(domain, path)
            emails |= get_page_emails(sub_url)
        except:
            continue
    
    return emails