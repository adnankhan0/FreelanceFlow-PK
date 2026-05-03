"""
Search Helper - Tavily API integration for FreelanceFlow PK
"""
from tavily import TavilyClient
from config import TAVILY_API_KEY

def _get_client():
    if not TAVILY_API_KEY:
        return None
    return TavilyClient(api_key=TAVILY_API_KEY)

def fetch_job_description(url):
    """Fetch and extract job description from URL"""
    try:
        client = _get_client()
        if not client:
            return f"Job posting URL provided: {url}. Tavily key is not configured, so paste the job text for best results."

        # Search for the URL content
        response = client.search(f"site:{url} job description requirements")

        # Extract relevant content from search results
        if response.get("results"):
            # Combine top results for context
            content = "\n".join([result.get("content", "") for result in response["results"][:3]])
            return content[:2000]  # Limit to 2000 chars

        # Fallback: return URL as reference
        return f"Job posting from: {url}"
    except Exception as e:
        print(f"Error fetching job description: {e}")
        return f"Reference job: {url}"

def search_market_rates(domain, experience_level, location="Pakistan"):
    """Search for current market rates in the domain"""
    try:
        client = _get_client()
        if not client:
            return ""

        query = f"{domain} freelancer rates {location} {experience_level}"
        response = client.search(query)

        if response.get("results"):
            rates_info = "\n".join([result.get("content", "") for result in response["results"][:3]])
            return rates_info[:1500]

        return f"Market research for {domain} in {location}"
    except Exception as e:
        print(f"Error searching market rates: {e}")
        return f"Unable to fetch real-time rates for {domain}"

def extract_text_from_url(url):
    """Extract text content from a URL"""
    try:
        client = _get_client()
        if not client:
            return ""

        response = client.search(f"extract text from {url}")

        if response.get("results"):
            text = response["results"][0].get("content", "")
            return text

        return ""
    except Exception as e:
        print(f"Error extracting from URL: {e}")
        return ""
