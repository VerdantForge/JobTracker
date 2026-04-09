"""
Integration tests for the main function with real file operations
"""
import unittest
import tempfile
import os
import json
import yaml
import sys
from unittest.mock import patch

# Add the parent directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from id_scraper import main, load_config, save_results_to_file, generate_filename_from_url


class TestMainFunctionIntegration(unittest.TestCase):
    """Integration tests for main function with real file operations"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        
        # Create test config
        self.test_config = {
            'target_search_urls': [
                'https://www.jobup.ch/en/jobs/?term=test%20job'
            ]
        }
        
        self.sample_job_urls = [
            'https://www.jobup.ch/en/jobs/detail/test-123/',
            'https://www.jobup.ch/en/jobs/detail/test-456/'
        ]
    
    def tearDown(self):
        """Clean up test fixtures"""
        # Change back to original directory
        os.chdir(self.original_cwd)
        
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_load_config_with_real_file(self):
        """Test loading configuration from real YAML file"""
        # Create config file
        config_path = os.path.join(self.test_dir, 'test_config.yml')
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.test_config, f)
        
        # Load config
        result = load_config(config_path)
        
        # Verify
        self.assertEqual(result, self.test_config)
        self.assertIn('target_search_urls', result)
    
    def test_save_results_to_file_with_real_file(self):
        """Test saving results to real JSON file"""
        # Change to test directory
        os.chdir(self.test_dir)
        
        filename = 'test_results.json'
        save_results_to_file(self.sample_job_urls, filename)
        
        # Verify file was created
        self.assertTrue(os.path.exists(filename))
        
        # Verify file contents
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertIn('scraped_at', data)
        self.assertEqual(data['total_jobs'], 2)
        self.assertEqual(data['job_urls'], self.sample_job_urls)
    
    def test_generate_filename_uniqueness(self):
        """Test that different URLs generate different filenames"""
        urls = [
            'https://www.jobup.ch/en/jobs/?term=developer',
            'https://www.jobup.ch/en/jobs/?term=manager',
            'https://www.jobup.ch/en/jobs/?term=analyst'
        ]
        
        filenames = [generate_filename_from_url(url) for url in urls]
        
        # All filenames should be unique
        self.assertEqual(len(filenames), len(set(filenames)))
        
        # All should be valid JSON filenames
        for filename in filenames:
            self.assertTrue(filename.endswith('.json'))
            self.assertTrue(filename.startswith('results_'))
    
    @patch('id_scraper.scrape_all_job_detail_urls_from_search_url')
    def test_main_function_end_to_end(self, mock_scrape):
        """Test main function end-to-end with real file operations"""
        # Setup mock to return test data
        mock_scrape.return_value = self.sample_job_urls
        
        # Change to test directory
        os.chdir(self.test_dir)
        
        # Create config file
        config_path = 'config.yml'
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.test_config, f)
        
        # Run main function
        with patch('builtins.print') as mock_print:
            main()
        
        # Verify scraping was called
        mock_scrape.assert_called_once_with(self.test_config['target_search_urls'][0])
        
        # Verify results file was created
        result_files = [f for f in os.listdir('.') if f.startswith('results_') and f.endswith('.json')]
        self.assertEqual(len(result_files), 1)
        
        # Verify file contents
        with open(result_files[0], 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertEqual(data['total_jobs'], 2)
        self.assertEqual(data['job_urls'], self.sample_job_urls)
        
        # Verify progress messages
        print_calls = [str(call) for call in mock_print.call_args_list]
        self.assertTrue(any("Found 1 search URLs to process" in call for call in print_calls))
        self.assertTrue(any("Scraping completed!" in call for call in print_calls))
    
    @patch('id_scraper.scrape_all_job_detail_urls_from_search_url')
    def test_main_function_multiple_urls(self, mock_scrape):
        """Test main function with multiple search URLs"""
        # Setup config with multiple URLs
        multi_config = {
            'target_search_urls': [
                'https://www.jobup.ch/en/jobs/?term=developer',
                'https://www.jobup.ch/en/jobs/?term=manager'
            ]
        }
        
        # Setup mock to return different data for each URL
        mock_scrape.side_effect = [
            ['https://www.jobup.ch/en/jobs/detail/dev-1/', 'https://www.jobup.ch/en/jobs/detail/dev-2/'],
            ['https://www.jobup.ch/en/jobs/detail/mgr-1/']
        ]
        
        # Change to test directory
        os.chdir(self.test_dir)
        
        # Create config file
        with open('config.yml', 'w', encoding='utf-8') as f:
            yaml.dump(multi_config, f)
        
        # Run main function
        main()
        
        # Verify both URLs were scraped
        self.assertEqual(mock_scrape.call_count, 2)
        
        # Verify two result files were created
        result_files = [f for f in os.listdir('.') if f.startswith('results_') and f.endswith('.json')]
        self.assertEqual(len(result_files), 2)
        
        # Verify contents of result files
        total_jobs = 0
        for result_file in result_files:
            with open(result_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            total_jobs += data['total_jobs']
        
        self.assertEqual(total_jobs, 3)  # 2 dev jobs + 1 mgr job


if __name__ == '__main__':
    unittest.main(verbosity=2)