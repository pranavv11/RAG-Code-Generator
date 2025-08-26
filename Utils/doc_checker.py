from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin, urlparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GITHUB_KEYWORDS = ["github.com", "git", "gh"]
OFFLINE_FORMATS = [".pdf", ".zip", ".tar.gz", ".tar", ".rar"]

class DocCheckResult:
    def __init__(self, source_type=None, link=None):
        """
        source_type: github, offline, none
        link: https://...github.com, none
        """
        self.source_type = source_type
        self.link = link

    def to_dict(self):
        return {"source_type": self.source_type, "link": self.link}

def check_docs_source(url: str) -> DocCheckResult:
    """
    Checks a docs website for github repository or offline download options
    :url: Documentation URL
    :return: DocCheckResult object
    """
    logger.info(f"Checking documentation URL: {url}")
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"URL Parsing failed: {e}")
        return DocCheckResult(source_type=None)
    
    soup = BeautifulSoup(res.text, "html.parser")

    github_link = _find_github_link(soup, base_url=url)
    if(github_link):
        logger.info(f"Found github repo: {github_link}")
        return DocCheckResult(source_type="github", link=github_link)
    
    offline_link = _find_offline_link(soup, base_url=url)
    if(offline_link):
        logger.info(f"Found Offline download link: {offline_link}")
        return DocCheckResult(source_type="offline", link=offline_link)
    
    return DocCheckResult(source_type=None)

def _find_github_link(soup: BeautifulSoup, base_url: str) -> str: 
    """ Searched for github repository links in the URL """        
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].lower()
        if any(keyword in href for keyword in GITHUB_KEYWORDS):
            return urljoin(base_url, href)
    
    return None

def _find_offline_link(soup: BeautifulSoup, base_url: str) -> str: 
    """ Searches for offline download links """
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].lower()
        if any(keyword in href for keyword in OFFLINE_FORMATS):
            return urljoin(base_url, href)
    return None


if __name__ == '__main__':
    test_url = "https://pandas.pydata.org/docs/"
    result = check_docs_source(test_url)
    print(result.to_dict())