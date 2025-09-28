import unittest
from unittest.mock import patch, Mock, mock_open, MagicMock
import json
import os
import sys
import tempfile
import yaml
from datetime import datetime

# Add the parent directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from id_scraper import (
    get_max_num_pages,
    get_next_page_url,
    scrape_job_detail_urls_from_page,
    scrape_all_job_detail_urls_from_search_url,
    load_config,
    generate_filename_from_url,
    save_results_to_file,
    main
)
from bs4 import BeautifulSoup


class TestIdScraper(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_data_dir = os.path.join(os.path.dirname(__file__), 'test_data')
        self.raw_data_dir = os.path.join(self.test_data_dir, 'raw_data')
        self.expected_data_dir = os.path.join(self.test_data_dir, 'expected')
        
        # Load expected URLs
        with open(os.path.join(self.expected_data_dir, 'expected_urls.json'), 'r') as f:
            self.expected_urls = json.load(f)
        
        # Load HTML pages
        self.pages = {}
        for page_num in [1, 2, 3]:
            page_file = os.path.join(self.raw_data_dir, f'page{page_num}.html')
            with open(page_file, 'r', encoding='utf-8') as f:
                self.pages[page_num] = f.read()
    
    def test_get_max_num_pages(self):
        """Test that get_max_num_pages correctly extracts the maximum number of pages"""
        # Test with page 1
        soup = BeautifulSoup(self.pages[1], 'html.parser')
        max_pages = get_max_num_pages(soup)
        self.assertEqual(max_pages, 3, "Should correctly identify 3 pages from page 1")
        
        # Test with page 2
        soup = BeautifulSoup(self.pages[2], 'html.parser')
        max_pages = get_max_num_pages(soup)
        self.assertEqual(max_pages, 3, "Should correctly identify 3 pages from page 2")
        
        # Test with page 3
        soup = BeautifulSoup(self.pages[3], 'html.parser')
        max_pages = get_max_num_pages(soup)
        self.assertEqual(max_pages, 3, "Should correctly identify 3 pages from page 3")
    
    def test_get_next_page_url(self):
        """Test that get_next_page_url generates correct URLs for subsequent pages"""
        soup = BeautifulSoup(self.pages[1], 'html.parser')
        max_pages = 3
        
        # Get all next page URLs
        next_urls = list(get_next_page_url(soup, max_pages))
        
        # Should generate URLs for pages 2 and 3
        self.assertEqual(len(next_urls), 2, "Should generate 2 URLs for pages 2 and 3")
        
        # Check that the URLs contain the correct page parameters
        self.assertIn('page=2', next_urls[0], "First URL should be for page 2")
        self.assertIn('page=3', next_urls[1], "Second URL should be for page 3")
        
        # Check that base URL structure is maintained
        for url in next_urls:
            self.assertIn('jobup.ch', url, "URLs should contain jobup.ch domain")
            self.assertIn('term=key%20account', url, "URLs should maintain search term")
    
    def test_scrape_job_detail_urls_from_page(self):
        """Test that job URLs are correctly extracted from each page"""
        expected_urls_per_page = len(self.expected_urls) // 3  # Assuming equal distribution
        
        for page_num in [1, 2, 3]:
            with self.subTest(page=page_num):
                soup = BeautifulSoup(self.pages[page_num], 'html.parser')
                job_urls = scrape_job_detail_urls_from_page(soup)
                
                # Check that we get job URLs
                self.assertIsInstance(job_urls, list, f"Page {page_num} should return a list")
                self.assertGreater(len(job_urls), 0, f"Page {page_num} should have job URLs")
                
                # Check URL format
                for url in job_urls:
                    self.assertIsInstance(url, str, "Each URL should be a string")
                    self.assertIn('https://www.jobup.ch/en/jobs/detail/', url, 
                                "URLs should have correct format")
                    self.assertTrue(url.endswith('/'), "URLs should end with /")
    
    def test_all_expected_urls_extracted(self):
        """Test that all expected URLs are extracted across all pages"""
        all_extracted_urls = []
        
        # Extract URLs from all pages
        for page_num in [1, 2, 3]:
            soup = BeautifulSoup(self.pages[page_num], 'html.parser')
            job_urls = scrape_job_detail_urls_from_page(soup)
            all_extracted_urls.extend(job_urls)
        
        # Normalize URLs for comparison (remove trailing slashes from expected if needed)
        expected_normalized = [url.rstrip('/') + '/' if not url.endswith('/') else url 
                              for url in self.expected_urls]
        extracted_normalized = [url.rstrip('/') + '/' if not url.endswith('/') else url 
                               for url in all_extracted_urls]
        
        # Check that we have the right number of URLs
        self.assertEqual(len(extracted_normalized), len(expected_normalized), 
                        f"Should extract {len(expected_normalized)} URLs, but got {len(extracted_normalized)}")
        
        # Check that all expected URLs are present
        for expected_url in expected_normalized:
            self.assertIn(expected_url, extracted_normalized, 
                         f"Expected URL {expected_url} should be in extracted URLs")
        
        # Check that no unexpected URLs are present
        for extracted_url in extracted_normalized:
            self.assertIn(extracted_url, expected_normalized, 
                         f"Extracted URL {extracted_url} should be in expected URLs")
    
    @patch('id_scraper.requests.get')
    def test_scrape_all_job_detail_urls_from_search_url(self, mock_get):
        """Test the main function with mocked requests"""
        # Create mock responses for each page
        mock_responses = []
        for page_num in [1, 2, 3]:
            mock_response = Mock()
            mock_response.content = self.pages[page_num].encode('utf-8')
            mock_response.raise_for_status.return_value = None
            mock_responses.append(mock_response)
        
        # Configure the mock to return different responses for different calls
        mock_get.side_effect = mock_responses
        
        # Test the main function
        search_url = "https://www.jobup.ch/en/jobs/?term=key%20account"
        result_urls = scrape_all_job_detail_urls_from_search_url(search_url)
        
        # Verify the mock was called correctly
        self.assertEqual(mock_get.call_count, 3, "Should make 3 requests (one for each page)")
        
        # Check first call is the original URL
        first_call_url = mock_get.call_args_list[0][0][0]
        self.assertEqual(first_call_url, search_url, "First call should be to the original URL")
        
        # Check subsequent calls are for pages 2 and 3
        for i, call in enumerate(mock_get.call_args_list[1:], 2):
            called_url = call[0][0]
            self.assertIn(f'page={i}', called_url, f"Call {i} should be for page {i}")
        
        # Verify results
        self.assertIsInstance(result_urls, list, "Should return a list of URLs")
        self.assertEqual(len(result_urls), len(self.expected_urls), 
                        f"Should return {len(self.expected_urls)} URLs")
        
        # Normalize URLs for comparison
        expected_normalized = [url.rstrip('/') + '/' if not url.endswith('/') else url 
                              for url in self.expected_urls]
        result_normalized = [url.rstrip('/') + '/' if not url.endswith('/') else url 
                            for url in result_urls]
        
        # Check that all expected URLs are present
        for expected_url in expected_normalized:
            self.assertIn(expected_url, result_normalized, 
                         f"Expected URL {expected_url} should be in results")
    
    @patch('id_scraper.requests.get')
    def test_scrape_all_job_detail_urls_request_error_handling(self, mock_get):
        """Test error handling when requests fail"""
        # Import requests to get the proper exception type
        import requests
        
        # Configure mock to raise a requests exception
        mock_get.side_effect = requests.RequestException("Network error")
        
        search_url = "https://www.jobup.ch/en/jobs/?term=key%20account"
        result_urls = scrape_all_job_detail_urls_from_search_url(search_url)
        
        # Should return empty list on error
        self.assertEqual(result_urls, [], "Should return empty list on network error")
    
    @patch('id_scraper.requests.get')
    def test_scrape_all_job_detail_urls_partial_failure(self, mock_get):
        """Test handling when some page requests fail"""
        # Import requests to get the proper exception type
        import requests
        
        # First request succeeds, subsequent ones fail
        mock_response1 = Mock()
        mock_response1.content = self.pages[1].encode('utf-8')
        mock_response1.raise_for_status.return_value = None
        
        call_count = 0
        def side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return mock_response1
            else:
                raise requests.RequestException("Network error")
        
        mock_get.side_effect = side_effect
        
        search_url = "https://www.jobup.ch/en/jobs/?term=key%20account"
        result_urls = scrape_all_job_detail_urls_from_search_url(search_url)
        
        # Should still return URLs from the first page
        self.assertGreater(len(result_urls), 0, "Should return URLs from successful first page")
        
        # Check that all returned URLs are valid
        for url in result_urls:
            self.assertIn('https://www.jobup.ch/en/jobs/detail/', url, 
                         "All returned URLs should be valid job detail URLs")


class TestMainFunction(unittest.TestCase):
    """Test class for main function and its helper functions"""
    
    def setUp(self):
        """Set up test fixtures for main function tests"""
        self.test_config = {
            'target_search_urls': [
                'https://www.jobup.ch/en/jobs/?term=key%20account',
                'https://www.jobup.ch/en/jobs/?term=sales%20manager'
            ]
        }
        
        self.sample_job_urls = [
            'https://www.jobup.ch/en/jobs/detail/123/',
            'https://www.jobup.ch/en/jobs/detail/456/',
            'https://www.jobup.ch/en/jobs/detail/789/'
        ]
    
    def test_load_config_success(self):
        """Test successful config loading"""
        config_content = yaml.dump(self.test_config)
        
        with patch('builtins.open', mock_open(read_data=config_content)):
            result = load_config('test_config.yml')
            
        self.assertEqual(result, self.test_config)
        self.assertIn('target_search_urls', result)
        self.assertEqual(len(result['target_search_urls']), 2)
    
    def test_load_config_file_not_found(self):
        """Test config loading when file doesn't exist"""
        with patch('builtins.open', side_effect=FileNotFoundError()):
            with patch('builtins.print') as mock_print:
                result = load_config('nonexistent.yml')
                
        self.assertEqual(result, {})
        mock_print.assert_called_with("Config file nonexistent.yml not found!")
    
    def test_load_config_yaml_error(self):
        """Test config loading with invalid YAML"""
        invalid_yaml = "invalid: yaml: content: [\n  - unclosed"
        
        with patch('builtins.open', mock_open(read_data=invalid_yaml)):
            with patch('builtins.print') as mock_print:
                result = load_config('invalid.yml')
                
        self.assertEqual(result, {})
        # Check that error message was printed
        mock_print.assert_called()
        self.assertTrue(any("Error parsing YAML" in str(call) for call in mock_print.call_args_list))
    
    def test_generate_filename_from_url_with_term(self):
        """Test filename generation with search term"""
        url = "https://www.jobup.ch/en/jobs/?term=key%20account&region=30"
        filename = generate_filename_from_url(url)
        
        self.assertIn('key_account', filename)
        self.assertTrue(filename.startswith('results_'))
        self.assertTrue(filename.endswith('.json'))
        self.assertRegex(filename, r'results_key_account_[a-f0-9]{8}\.json')
    
    def test_generate_filename_from_url_without_term(self):
        """Test filename generation without search term"""
        url = "https://www.jobup.ch/en/jobs/?region=30&publication-date=7"
        filename = generate_filename_from_url(url)
        
        self.assertTrue(filename.startswith('results_'))
        self.assertTrue(filename.endswith('.json'))
        self.assertRegex(filename, r'results_[a-f0-9]{8}\.json')
    
    def test_generate_filename_consistency(self):
        """Test that same URL generates same filename"""
        url = "https://www.jobup.ch/en/jobs/?term=developer"
        filename1 = generate_filename_from_url(url)
        filename2 = generate_filename_from_url(url)
        
        self.assertEqual(filename1, filename2)
    
    @patch('builtins.open', new_callable=mock_open)
    @patch('json.dump')
    @patch('id_scraper.datetime')
    def test_save_results_to_file_success(self, mock_datetime, mock_json_dump, mock_file):
        """Test successful saving of results to file"""
        # Mock datetime
        mock_now = datetime(2025, 9, 28, 10, 30, 45)
        mock_datetime.now.return_value = mock_now
        
        filename = "test_results.json"
        save_results_to_file(self.sample_job_urls, filename)
        
        # Verify file was opened for writing
        mock_file.assert_called_once_with(filename, 'w', encoding='utf-8')
        
        # Verify json.dump was called with correct data
        mock_json_dump.assert_called_once()
        call_args = mock_json_dump.call_args[0]
        saved_data = call_args[0]
        
        self.assertEqual(saved_data['total_jobs'], 3)
        self.assertEqual(saved_data['job_urls'], self.sample_job_urls)
        self.assertEqual(saved_data['scraped_at'], mock_now.isoformat())
    
    @patch('builtins.open', side_effect=IOError("Permission denied"))
    def test_save_results_to_file_io_error(self, mock_file):
        """Test handling of IO errors when saving results"""
        with patch('builtins.print') as mock_print:
            save_results_to_file(self.sample_job_urls, "test_results.json")
            
        mock_print.assert_called()
        # Check that error message was printed
        self.assertTrue(any("Error saving to" in str(call) for call in mock_print.call_args_list))
    
    @patch('id_scraper.save_results_to_file')
    @patch('id_scraper.generate_filename_from_url')
    @patch('id_scraper.scrape_all_job_detail_urls_from_search_url')
    @patch('id_scraper.load_config')
    def test_main_function_success(self, mock_load_config, mock_scrape, mock_generate_filename, mock_save):
        """Test successful execution of main function"""
        # Setup mocks
        mock_load_config.return_value = self.test_config
        mock_scrape.side_effect = [
            ['https://www.jobup.ch/en/jobs/detail/123/', 'https://www.jobup.ch/en/jobs/detail/456/'],
            ['https://www.jobup.ch/en/jobs/detail/789/']
        ]
        mock_generate_filename.side_effect = ['results_1.json', 'results_2.json']
        
        with patch('builtins.print') as mock_print:
            main()
        
        # Verify config was loaded
        mock_load_config.assert_called_once()
        
        # Verify scraping was called for each URL
        self.assertEqual(mock_scrape.call_count, 2)
        mock_scrape.assert_any_call(self.test_config['target_search_urls'][0])
        mock_scrape.assert_any_call(self.test_config['target_search_urls'][1])
        
        # Verify filename generation was called for each URL
        self.assertEqual(mock_generate_filename.call_count, 2)
        
        # Verify save was called for each result
        self.assertEqual(mock_save.call_count, 2)
        mock_save.assert_any_call(['https://www.jobup.ch/en/jobs/detail/123/', 'https://www.jobup.ch/en/jobs/detail/456/'], 'results_1.json')
        mock_save.assert_any_call(['https://www.jobup.ch/en/jobs/detail/789/'], 'results_2.json')
        
        # Verify progress messages were printed
        mock_print.assert_called()
        print_calls = [str(call) for call in mock_print.call_args_list]
        self.assertTrue(any("Found 2 search URLs to process" in call for call in print_calls))
        self.assertTrue(any("Scraping completed!" in call for call in print_calls))
    
    @patch('id_scraper.load_config')
    def test_main_function_no_config(self, mock_load_config):
        """Test main function when config is empty or missing"""
        mock_load_config.return_value = {}
        
        with patch('builtins.print') as mock_print:
            main()
        
        mock_print.assert_called_with("No target_search_urls found in config.yml")
    
    @patch('id_scraper.load_config')
    def test_main_function_empty_urls(self, mock_load_config):
        """Test main function when target_search_urls is empty"""
        mock_load_config.return_value = {'target_search_urls': []}
        
        with patch('builtins.print') as mock_print:
            main()
        
        mock_print.assert_called_with("No search URLs found in configuration")
    
    @patch('id_scraper.save_results_to_file')
    @patch('id_scraper.generate_filename_from_url')
    @patch('id_scraper.scrape_all_job_detail_urls_from_search_url')
    @patch('id_scraper.load_config')
    def test_main_function_no_results_found(self, mock_load_config, mock_scrape, mock_generate_filename, mock_save):
        """Test main function when no job URLs are found"""
        mock_load_config.return_value = {'target_search_urls': ['https://example.com']}
        mock_scrape.return_value = []  # No URLs found
        
        with patch('builtins.print') as mock_print:
            main()
        
        # Verify scraping was attempted
        mock_scrape.assert_called_once_with('https://example.com')
        
        # Verify no save was called since no URLs were found
        mock_save.assert_not_called()
        mock_generate_filename.assert_not_called()
        
        # Verify error message was printed
        print_calls = [str(call) for call in mock_print.call_args_list]
        self.assertTrue(any("No job URLs found for search URL" in call for call in print_calls))
    
    @patch('id_scraper.save_results_to_file')
    @patch('id_scraper.generate_filename_from_url')
    @patch('id_scraper.scrape_all_job_detail_urls_from_search_url')
    @patch('id_scraper.load_config')
    def test_main_function_mixed_results(self, mock_load_config, mock_scrape, mock_generate_filename, mock_save):
        """Test main function when some URLs return results and others don't"""
        mock_load_config.return_value = {
            'target_search_urls': [
                'https://example1.com',
                'https://example2.com',
                'https://example3.com'
            ]
        }
        # First URL returns results, second returns empty, third returns results
        mock_scrape.side_effect = [
            ['https://www.jobup.ch/en/jobs/detail/123/'],
            [],
            ['https://www.jobup.ch/en/jobs/detail/456/', 'https://www.jobup.ch/en/jobs/detail/789/']
        ]
        mock_generate_filename.side_effect = ['results_1.json', 'results_3.json']
        
        with patch('builtins.print') as mock_print:
            main()
        
        # Verify all URLs were attempted
        self.assertEqual(mock_scrape.call_count, 3)
        
        # Verify save was called only for URLs with results (2 times)
        self.assertEqual(mock_save.call_count, 2)
        
        # Verify error message was printed for the empty result
        print_calls = [str(call) for call in mock_print.call_args_list]
        self.assertTrue(any("No job URLs found for search URL: https://example2.com" in call for call in print_calls))


if __name__ == '__main__':
    # Run with verbose output
    unittest.main(verbosity=2)
