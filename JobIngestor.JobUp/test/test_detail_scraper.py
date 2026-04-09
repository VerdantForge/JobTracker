"""
Tests for JobUp.ch Detail Scraper

This module contains tests to validate the detail scraper against expected output.
"""

import json
import os
import pytest
from detail_scraper import JobUpDetailScraper


class TestJobUpDetailScraper:
    """Test cases for JobUpDetailScraper."""
    
    def setup_method(self):
        """Set up test environment."""
        self.scraper = JobUpDetailScraper()
        self.test_data_dir = os.path.join(os.path.dirname(__file__), 'test_data')
        self.raw_data_dir = os.path.join(self.test_data_dir, 'raw_data')
        self.expected_data_dir = os.path.join(self.test_data_dir, 'expected')
    
    def load_test_html(self, filename='job_details.html'):
        """Load test HTML file."""
        file_path = os.path.join(self.raw_data_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def load_expected_json(self, filename='expected_job_detail.json'):
        """Load expected JSON output."""
        file_path = os.path.join(self.expected_data_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def test_scrape_job_detail_structure(self):
        """Test that scraper returns the correct structure."""
        html_content = self.load_test_html()
        result = self.scraper.scrape_job_detail(
            html_content, 
            'https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/'
        )
        
        # Check top-level structure
        assert 'job_posting' in result
        assert 'company' in result
        assert 'metadata' in result
        
        # Check job_posting structure
        job_posting = result['job_posting']
        required_job_fields = [
            'title', 'description', 'descriptionLanguageCode', 'applicationLink',
            'applicationType', 'location', 'workloadFte', 'contractType',
            'publishedAt', 'spokenLanguageRequirements', 'externalIds'
        ]
        for field in required_job_fields:
            assert field in job_posting, f"Missing field: {field}"
        
        # Check company structure
        company = result['company']
        required_company_fields = [
            'name', 'description', 'location', 'employeeCount', 'externalIds'
        ]
        for field in required_company_fields:
            assert field in company, f"Missing field: {field}"
        
        # Check metadata structure
        metadata = result['metadata']
        required_metadata_fields = [
            'source', 'original_url', 'scraped_at', 'job_id', 'company_id',
            'industry', 'category'
        ]
        for field in required_metadata_fields:
            assert field in metadata, f"Missing field: {field}"
    
    def test_scrape_job_detail_values(self):
        """Test that scraper extracts the correct values."""
        html_content = self.load_test_html()
        expected_data = self.load_expected_json()
        
        result = self.scraper.scrape_job_detail(
            html_content, 
            'https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/'
        )
        
        # Test job posting values
        job_posting = result['job_posting']
        expected_job = expected_data['job_posting']
        
        assert job_posting['title'] == expected_job['title']
        assert job_posting['descriptionLanguageCode'] == expected_job['descriptionLanguageCode']
        assert job_posting['applicationLink'] == expected_job['applicationLink']
        assert job_posting['applicationType'] == expected_job['applicationType']
        assert job_posting['location'] == expected_job['location']
        assert job_posting['workloadFte'] == expected_job['workloadFte']
        assert job_posting['contractType'] == expected_job['contractType']
        assert len(job_posting['externalIds']) == len(expected_job['externalIds'])
        
        # Test external IDs
        if job_posting['externalIds'] and expected_job['externalIds']:
            assert job_posting['externalIds'][0]['system'] == expected_job['externalIds'][0]['system']
            assert job_posting['externalIds'][0]['value'] == expected_job['externalIds'][0]['value']
        
        # Test company values
        company = result['company']
        expected_company = expected_data['company']
        
        assert company['name'] == expected_company['name']
        assert company['location'] == expected_company['location']
        assert company['employeeCount'] == expected_company['employeeCount']
        
        # Test company external IDs
        if company['externalIds'] and expected_company['externalIds']:
            assert company['externalIds'][0]['system'] == expected_company['externalIds'][0]['system']
            assert company['externalIds'][0]['value'] == expected_company['externalIds'][0]['value']
        
        # Test metadata values
        metadata = result['metadata']
        expected_metadata = expected_data['metadata']
        
        assert metadata['source'] == expected_metadata['source']
        assert metadata['original_url'] == expected_metadata['original_url']
        assert metadata['job_id'] == expected_metadata['job_id']
        assert metadata['company_id'] == expected_metadata['company_id']
        assert metadata['industry'] == expected_metadata['industry']
        assert metadata['category'] == expected_metadata['category']
    
    def test_description_extraction(self):
        """Test that job description is properly extracted and cleaned."""
        html_content = self.load_test_html()
        result = self.scraper.scrape_job_detail(
            html_content, 
            'https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/'
        )
        
        description = result['job_posting']['description']
        
        # Check that description is not empty
        assert description.strip() != ''
        
        # Check that it contains expected content (key phrases from the job)
        assert 'CPAutomation' in description
        assert 'programmation' in description
        assert 'automate' in description
        
        # Check that HTML tags are removed
        assert '<' not in description
        assert '>' not in description
    
    def test_language_detection(self):
        """Test language detection functionality."""
        # Test French text
        french_text = "Concevoir, développer, coder, qualifier, améliorer et documenter des logiciels"
        lang = self.scraper._detect_language(french_text)
        assert lang == 'fr'
        
        # Test English text
        english_text = "Design, develop, code, qualify, improve and document software"
        lang = self.scraper._detect_language(english_text)
        assert lang == 'en'
        
        # Test empty text
        lang = self.scraper._detect_language('')
        assert lang == 'en'  # Default
    
    def test_fetch_html_method_exists(self):
        """Test that the fetch_html method exists and has proper signature."""
        # Just test that the method exists - we won't make actual HTTP requests in tests
        assert hasattr(self.scraper, 'fetch_html')
        assert hasattr(self.scraper, 'scrape_from_url')
        assert hasattr(self.scraper, 'session')
    
    def test_scrape_job_detail_with_url_parameter(self):
        """Test that scrape_job_detail accepts url parameter."""
        html_content = self.load_test_html()
        
        # Test that the method accepts both html_content and url parameters
        result = self.scraper.scrape_job_detail(
            html_content=html_content,
            url='https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/'
        )
        
        # Should work the same as before
        assert 'job_posting' in result
        assert 'company' in result
        assert 'metadata' in result
    
    def test_json_ld_extraction(self):
        """Test JSON-LD structured data extraction."""
        from bs4 import BeautifulSoup
        html_content = self.load_test_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        json_ld_data = self.scraper._extract_json_ld(soup)
        
        assert json_ld_data is not None
        assert 'job_posting' in json_ld_data
        
        job_data = json_ld_data['job_posting']
        assert job_data['title'] == 'Software Development Engineer'
        assert job_data['@type'] == 'JobPosting'


def main():
    """Run tests manually if executed directly."""
    test_instance = TestJobUpDetailScraper()
    test_instance.setup_method()
    
    print("Running scraper tests...")
    
    try:
        test_instance.test_scrape_job_detail_structure()
        print("✓ Structure test passed")
        
        test_instance.test_scrape_job_detail_values()
        print("✓ Values test passed")
        
        test_instance.test_description_extraction()
        print("✓ Description extraction test passed")
        
        test_instance.test_language_detection()
        print("✓ Language detection test passed")
        
        test_instance.test_fetch_html_method_exists()
        print("✓ URL functionality test passed")
        
        test_instance.test_scrape_job_detail_with_url_parameter()
        print("✓ URL parameter test passed")
        
        print("\nAll tests passed! 🎉")
        
        # Also output the scraped data for manual inspection
        html_content = test_instance.load_test_html()
        result = test_instance.scraper.scrape_job_detail(
            html_content, 
            'https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/'
        )
        
        print("\n" + "="*50)
        print("SCRAPED DATA:")
        print("="*50)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        raise


if __name__ == '__main__':
    main()
