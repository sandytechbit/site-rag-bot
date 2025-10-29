import React, { useState } from 'react';
import axios from 'axios';
import { toast } from 'react-hot-toast';
import { FaSpinner } from 'react-icons/fa';

interface CrawlerFormProps {
  apiUrl?: string;
}

const CrawlerForm: React.FC<CrawlerFormProps> = ({
  apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
}) => {
  const [url, setUrl] = useState('');
  const [isSitemap, setIsSitemap] = useState(false);
  const [maxPages, setMaxPages] = useState(10);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!url.trim()) {
      toast.error('Please enter a valid URL');
      return;
    }
    
    setIsLoading(true);
    
    try {
      const endpoint = isSitemap ? 'sitemap' : 'crawl';
      const response = await axios.post(`${apiUrl}/api/v1/crawler/${endpoint}`, {
        url: url.trim(),
        max_pages: maxPages
      });
      
      toast.success(response.data.message || 'Crawling started successfully');
    } catch (error: any) {
      console.error('Error starting crawler:', error);
      toast.error(error.response?.data?.detail || 'Failed to start crawler');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Crawler Configuration</h2>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Add content to your knowledge base by crawling a website or sitemap.
        </p>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="url" className="block text-sm font-medium text-gray-700 dark:text-gray-300">
            URL to Crawl
          </label>
          <input
            type="url"
            id="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://example.com"
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            required
          />
        </div>
        
        <div className="flex items-center">
          <input
            type="checkbox"
            id="isSitemap"
            checked={isSitemap}
            onChange={(e) => setIsSitemap(e.target.checked)}
            className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500 dark:border-gray-600"
          />
          <label htmlFor="isSitemap" className="ml-2 block text-sm text-gray-700 dark:text-gray-300">
            This URL is a sitemap
          </label>
        </div>
        
        <div>
          <label htmlFor="maxPages" className="block text-sm font-medium text-gray-700 dark:text-gray-300">
            Maximum Pages to Crawl
          </label>
          <input
            type="number"
            id="maxPages"
            value={maxPages}
            onChange={(e) => setMaxPages(parseInt(e.target.value))}
            min="1"
            max="100"
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          />
          <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
            Limit the number of pages to crawl (1-100)
          </p>
        </div>
        
        <div className="pt-2">
          <button
            type="submit"
            disabled={isLoading || !url.trim()}
            className={`w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
                      ${(isLoading || !url.trim()) ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            {isLoading ? (
              <>
                <FaSpinner className="animate-spin mr-2" /> 
                <span>Processing...</span>
              </>
            ) : (
              'Start Crawling'
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default CrawlerForm;