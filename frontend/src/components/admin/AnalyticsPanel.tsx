import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { toast } from 'react-hot-toast';
import { FaSpinner, FaSearch, FaExclamationTriangle } from 'react-icons/fa';

interface QueryLog {
  id: number;
  query: string;
  timestamp: string;
  is_out_of_domain: boolean;
}

interface AnalyticsSummary {
  total_queries: number;
  out_of_domain_queries: number;
  total_documents: number;
  total_chunks: number;
  average_chunks_per_document: number;
}

interface AnalyticsPanelProps {
  apiUrl?: string;
}

const AnalyticsPanel: React.FC<AnalyticsPanelProps> = ({
  apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
}) => {
  const [queryLogs, setQueryLogs] = useState<QueryLog[]>([]);
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    setIsLoading(true);
    try {
      // Fetch query logs
      const logsResponse = await axios.get(`${apiUrl}/api/v1/admin/query-logs`);
      setQueryLogs(logsResponse.data);
      
      // Fetch analytics summary
      const summaryResponse = await axios.get(`${apiUrl}/api/v1/admin/analytics`);
      setSummary(summaryResponse.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
      toast.error('Failed to load analytics data');
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString();
  };

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Analytics Dashboard</h2>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          View usage statistics and query logs for your RAG bot.
        </p>
      </div>
      
      {isLoading ? (
        <div className="flex justify-center py-8">
          <FaSpinner className="animate-spin h-8 w-8 text-blue-500" />
        </div>
      ) : (
        <>
          {/* Summary Cards */}
          {summary && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-white dark:bg-gray-800 overflow-hidden shadow rounded-lg">
                <div className="px-4 py-5 sm:p-6">
                  <dt className="text-sm font-medium text-gray-500 dark:text-gray-400 truncate">
                    Total Queries
                  </dt>
                  <dd className="mt-1 text-3xl font-semibold text-gray-900 dark:text-white">
                    {summary.total_queries}
                  </dd>
                  <dd className="mt-1 text-sm text-red-500">
                    {summary.out_of_domain_queries} out of domain ({summary.total_queries > 0 ? 
                      Math.round((summary.out_of_domain_queries / summary.total_queries) * 100) : 0}%)
                  </dd>
                </div>
              </div>
              
              <div className="bg-white dark:bg-gray-800 overflow-hidden shadow rounded-lg">
                <div className="px-4 py-5 sm:p-6">
                  <dt className="text-sm font-medium text-gray-500 dark:text-gray-400 truncate">
                    Total Documents
                  </dt>
                  <dd className="mt-1 text-3xl font-semibold text-gray-900 dark:text-white">
                    {summary.total_documents}
                  </dd>
                </div>
              </div>
              
              <div className="bg-white dark:bg-gray-800 overflow-hidden shadow rounded-lg">
                <div className="px-4 py-5 sm:p-6">
                  <dt className="text-sm font-medium text-gray-500 dark:text-gray-400 truncate">
                    Total Chunks
                  </dt>
                  <dd className="mt-1 text-3xl font-semibold text-gray-900 dark:text-white">
                    {summary.total_chunks}
                  </dd>
                  <dd className="mt-1 text-sm text-gray-500">
                    Avg. {summary.average_chunks_per_document.toFixed(1)} per document
                  </dd>
                </div>
              </div>
            </div>
          )}
          
          {/* Query Logs */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-4">Recent Queries</h3>
            
            {queryLogs.length === 0 ? (
              <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                No queries have been logged yet.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
                  <thead className="bg-gray-50 dark:bg-gray-800">
                    <tr>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                        ID
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                        Query
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                        Timestamp
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                        Status
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200 dark:bg-gray-900 dark:divide-gray-700">
                    {queryLogs.map((log) => (
                      <tr key={log.id}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-200">
                          {log.id}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-900 dark:text-gray-200 max-w-md truncate">
                          <div className="flex items-center">
                            <FaSearch className="mr-2 text-gray-400" />
                            <span>{log.query}</span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
                          {formatDate(log.timestamp)}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          {log.is_out_of_domain ? (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200">
                              <FaExclamationTriangle className="mr-1" />
                              Out of Domain
                            </span>
                          ) : (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200">
                              In Domain
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

export default AnalyticsPanel;