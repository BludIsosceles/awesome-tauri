import re
import requests
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

def check_link(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
        }
        if "github.com" in url or "gitlab.com" in url or "bitbucket.org" in url:
             response = requests.get(url, headers=headers, allow_redirects=True, timeout=20) # Increased timeout
        else:
             response = requests.head(url, headers=headers, allow_redirects=True, timeout=20) # Increased timeout

        if response.status_code >= 400:
            if response.request.method == 'HEAD':
                response = requests.get(url, headers=headers, allow_redirects=True, timeout=20)
                if response.status_code >= 400:
                    return f"BROKEN: {url} (status code: {response.status_code} after GET fallback)"
            else:
                 return f"BROKEN: {url} (status code: {response.status_code})"

    except requests.exceptions.RequestException as e:
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=20)
            if response.status_code >= 400:
                return f"BROKEN: {url} (status code: {response.status_code} after GET)"
        except requests.exceptions.RequestException as e_get:
            return f"ERROR: {url} ({e_get})"
    return None

def main():
    urls_to_check = []
    if len(sys.argv) > 1:
        urls_to_check = sys.argv[1:]
    else:
        try:
            with open('README.md', 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            print("Error: README.md not found.")
            return

        link_regex = re.compile(r'(?<!\!)\[.*?\]\((https?://.*?)\)')
        urls_to_check = link_regex.findall(content)
        urls_to_check = sorted(list(set(u for u in urls_to_check if not u.startswith('#'))))

    if not urls_to_check:
        print("No URLs to check.")
        return

    print(f"Found {len(urls_to_check)} unique links to check.")

    broken_links = []
    with ThreadPoolExecutor(max_workers=5) as executor: # Reduced workers
        future_to_url = {executor.submit(check_link, url): url for url in urls_to_check}
        total_urls = len(urls_to_check)
        for i, future in enumerate(as_completed(future_to_url)):
            result = future.result()
            if result:
                broken_links.append(result)
            print(f"Progress: {i + 1}/{total_urls}", end='\r')

    print("\n\nFinished checking links.")

    if broken_links:
        print("\nFound broken or problematic links:")
        for link in sorted(broken_links):
            print(link)
    else:
        print("\nNo broken links found.")

if __name__ == "__main__":
    main()
