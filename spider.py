import os
import argparse
import requests
from bs4 import BeautifulSoup
from collections import deque
from urllib.parse import urljoin, urlparse

visited_urls = set()

# 403 hatası almamak için user agent 
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_extension(url):
    """URL'den sorgu parametrelerini temizleyip sadece dosya uzantısını alır."""
    path = urlparse(url).path
    return os.path.splitext(path)[1].lower()

def download_image(img_url, save_path):
    """Görseli indirir ve belirtilen yola kaydeder."""
    try:
        response = requests.get(img_url, stream=True, timeout=10, headers=HEADERS)
        response.raise_for_status()

        filename = os.path.basename(urlparse(img_url).path) # parametre temizle
        if not filename:
            return
            
        full_path = os.path.join(save_path, filename)

        with open(full_path, 'wb') as f:
            for chunk in response.iter_content(8192):
                f.write(chunk)
        print(f"Downloaded: {img_url}")

    except requests.exceptions.RequestException as e:
        print(f"Error (Download): {img_url} - {e}")
    except Exception as e:
        print(f"Error (File Write): {img_url} - {e}")

def crawl_website(url, max_depth, save_path, recursive):
    """Web sitesini tarar ve görselleri indirir."""
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}
    queue = deque([(url, 0)])
    base_netloc = urlparse(url).netloc

    while queue:
        current_url, depth = queue.popleft()

        if depth > max_depth or current_url in visited_urls:
            continue

        visited_urls.add(current_url)
        print(f"\n🔎 Crawling (Depth: {depth}): {current_url}")

        try:
            response = requests.get(current_url, timeout=10, headers=HEADERS)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            for img_tag in soup.find_all('img'):
                img_url = img_tag.get('src')
                if not img_url:
                    continue
                
                img_url = urljoin(current_url, img_url)
                ext = get_extension(img_url)

                if ext in image_extensions:
                    download_image(img_url, save_path)
            
            if recursive and depth < max_depth:
                for a_tag in soup.find_all('a', href=True):
                    link_url = urljoin(current_url, a_tag['href'])
                    link_url = link_url.split('#')[0] # Sayfa içi anchor tag'leri yoksay
                    
                    if urlparse(link_url).netloc == base_netloc and link_url not in visited_urls:
                        queue.append((link_url, depth + 1))

        except requests.exceptions.RequestException as e:
            print(f"Error (Crawl): {current_url} - {e}")
        except Exception as e:
            print(f"Error (Parse): {current_url} - {e}")

def main():
    parser = argparse.ArgumentParser(description="Recursively downloads images from a website.")
    parser.add_argument("-r", "--recursive", action="store_true", help="Recursively downloads images.")
    # deneme
    # parser.add_argument("--recursive", action="store_true", help="Recursively downloads images.")
    parser.add_argument("-l", "--level", type=int, nargs='?', const=5, default=5, help="Maximum depth level for recursive download (default: 5).")
    parser.add_argument("-p", "--path", default="./data/", help="Path to save the downloaded files (default: ./data/).")
    parser.add_argument("url", help="The URL of the website to start from.")
    args = parser.parse_args()

    os.makedirs(args.path, exist_ok=True)
    
    max_depth = args.level if args.recursive else 0

    crawl_website(args.url, max_depth, args.path, args.recursive)
    print("\n✨ Crawl finished.")

if __name__ == "__main__":
    main()