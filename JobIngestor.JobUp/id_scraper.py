
import json
import re
import requests
from bs4 import BeautifulSoup
from typing import Generator


def get_max_num_pages(soup) -> int:
    """Extract the maximum number of pages from the search results page."""
    # Look for the embedded JavaScript data
    script_tags = soup.find_all('script')
    for script in script_tags:
        if script.string and '__INIT__' in script.string:
            # Extract the JSON data
            init_match = re.search(r'__INIT__\s*=\s*({.*?});', script.string, re.DOTALL)
            if init_match:
                try:
                    init_data = json.loads(init_match.group(1))
                    # Navigate to the pagination info
                    if ('vacancy' in init_data and 
                        'results' in init_data['vacancy'] and 
                        'main' in init_data['vacancy']['results'] and
                        'meta' in init_data['vacancy']['results']['main']):
                        return init_data['vacancy']['results']['main']['meta'].get('numPages', 0)
                except json.JSONDecodeError:
                    pass
    return 0


def get_next_page_url(soup, max_pages: int) -> Generator[str, None, None]:
    """Generator which yields the next page url"""
    # Extract the current search URL pattern from the page
    canonical_link = soup.find('link', {'rel': 'canonical'})
    if canonical_link and canonical_link.get('href'):
        base_url = canonical_link['href']
        
        # Generate URLs for pages 2 through max_pages
        for page_num in range(2, max_pages + 1):
            # Add page parameter to the URL
            separator = '&' if '?' in base_url else '?'
            next_url = f"{base_url}{separator}page={page_num}"
            yield next_url


def scrape_job_detail_urls_from_page(soup) -> list[str]:
    """Extract all job detail URLs from a search results page."""
    job_urls = []
    
    # Look for the embedded JavaScript data
    script_tags = soup.find_all('script')
    for script in script_tags:
        if script.string and '__INIT__' in script.string:
            # Extract the JSON data
            init_match = re.search(r'__INIT__\s*=\s*({.*?});', script.string, re.DOTALL)
            if init_match:
                try:
                    init_data = json.loads(init_match.group(1))
                    # Navigate to the job results
                    if ('vacancy' in init_data and 
                        'results' in init_data['vacancy'] and 
                        'main' in init_data['vacancy']['results'] and
                        'results' in init_data['vacancy']['results']['main']):
                        
                        results = init_data['vacancy']['results']['main']['results']
                        for job in results:
                            if 'id' in job:
                                job_id = job['id']
                                job_url = f"https://www.jobup.ch/en/jobs/detail/{job_id}/"
                                job_urls.append(job_url)
                        break
                except json.JSONDecodeError:
                    pass
    
    return job_urls


def scrape_all_job_detail_urls_from_search_url(search_url: str) -> list[str]:
    """Scrape all job detail URLs from all pages of a search URL."""
    all_job_urls = []
    
    try:
        # Get the first page
        response = requests.get(search_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Get job URLs from the first page
        page_urls = scrape_job_detail_urls_from_page(soup)
        all_job_urls.extend(page_urls)
        
        # Get the maximum number of pages
        max_pages = get_max_num_pages(soup)
        
        # If there are additional pages, scrape them too
        if max_pages > 1:
            for next_url in get_next_page_url(soup, max_pages):
                try:
                    response = requests.get(next_url)
                    response.raise_for_status()
                    next_soup = BeautifulSoup(response.content, 'html.parser')
                    page_urls = scrape_job_detail_urls_from_page(next_soup)
                    all_job_urls.extend(page_urls)
                except requests.RequestException as e:
                    print(f"Error fetching {next_url}: {e}")
                    continue
                    
    except requests.RequestException as e:
        print(f"Error fetching initial URL {search_url}: {e}")
        return []
    
    return all_job_urls
