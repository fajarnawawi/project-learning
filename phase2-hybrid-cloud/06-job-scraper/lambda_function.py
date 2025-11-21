"""
Job Scraper - AWS Lambda function to scrape job listings
Demonstrates: Serverless automation, web scraping, scheduled tasks
"""

import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import boto3
import os

# Configuration
JOB_SEARCH_URL = "https://remoteok.com/remote-python-jobs"  # Example job board
KEYWORDS = ["junior", "entry level", "python", "developer"]
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'JobListings')


def lambda_handler(event, context):
    """
    Main Lambda handler function.

    This function is called by AWS Lambda when triggered.

    Args:
        event: Event data (from EventBridge, API Gateway, etc.)
        context: Lambda runtime information

    Returns:
        Response object with status code and body
    """
    print(f"Job scraper started at {datetime.now().isoformat()}")

    try:
        # Scrape job listings
        jobs = scrape_jobs(JOB_SEARCH_URL)
        print(f"Found {len(jobs)} job listings")

        # Filter by keywords
        filtered_jobs = filter_jobs(jobs, KEYWORDS)
        print(f"Filtered to {len(filtered_jobs)} matching jobs")

        # Save to DynamoDB
        if filtered_jobs:
            save_jobs(filtered_jobs)
            message = f"Successfully processed {len(filtered_jobs)} jobs"
        else:
            message = "No matching jobs found"

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': message,
                'jobs_found': len(jobs),
                'jobs_matching': len(filtered_jobs)
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Error processing jobs',
                'error': str(e)
            })
        }


def scrape_jobs(url: str) -> list:
    """
    Scrape job listings from the target website.

    Note: This is a simple example. Real scraping may require:
    - Headers to mimic browser requests
    - Handling pagination
    - Dealing with JavaScript-rendered content (use Selenium)
    - Respecting robots.txt
    """
    jobs = []

    try:
        # Send request with headers to avoid blocking
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')

        # Example: RemoteOK.com structure (adjust for your target site)
        # This is illustrative - real implementation depends on site structure
        job_listings = soup.find_all('tr', class_='job')

        for job in job_listings[:20]:  # Limit to first 20 jobs
            try:
                # Extract job details (structure varies by site)
                title_elem = job.find('h2', class_='title')
                company_elem = job.find('h3', class_='company')
                link_elem = job.find('a', class_='preventLink')

                if title_elem and company_elem:
                    jobs.append({
                        'title': title_elem.text.strip(),
                        'company': company_elem.text.strip(),
                        'link': f"https://remoteok.com{link_elem['href']}" if link_elem else '',
                        'scraped_at': datetime.now().isoformat()
                    })
            except Exception as e:
                print(f"Error parsing job: {e}")
                continue

    except requests.RequestException as e:
        print(f"Request error: {e}")
        # Return empty list on error

    return jobs


def filter_jobs(jobs: list, keywords: list) -> list:
    """
    Filter jobs that contain any of the specified keywords.
    """
    filtered = []

    for job in jobs:
        title_lower = job['title'].lower()
        company_lower = job['company'].lower()

        # Check if any keyword is in title or company
        if any(keyword.lower() in title_lower or keyword.lower() in company_lower
               for keyword in keywords):
            filtered.append(job)

    return filtered


def save_jobs(jobs: list) -> None:
    """
    Save job listings to DynamoDB.

    Note: In Lambda, use environment variables for configuration.
    """
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(DYNAMODB_TABLE)

    for job in jobs:
        try:
            # Use job title + company as unique ID
            job_id = f"{job['company']}_{job['title']}".replace(' ', '_')

            table.put_item(
                Item={
                    'JobID': job_id,
                    'Title': job['title'],
                    'Company': job['company'],
                    'Link': job.get('link', ''),
                    'ScrapedAt': job['scraped_at'],
                    'Keywords': ', '.join(KEYWORDS)
                }
            )
            print(f"Saved: {job['title']} at {job['company']}")
        except Exception as e:
            print(f"Error saving job: {e}")


# For local testing
if __name__ == "__main__":
    # Test the function locally
    result = lambda_handler({}, None)
    print(json.dumps(result, indent=2))
