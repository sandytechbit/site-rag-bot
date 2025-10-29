import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { toast } from 'react-hot-toast';
import { FaSync, FaSpinner } from 'react-icons/fa';

interface Document {
  id: number;
  title: string;
  url: string;
  created_at: string;
  chunk_count: number;
}

interface ReindexPanelProps {
  apiUrl?: string;
}

const ReindexPanel: React.FC<ReindexPanelProps> = ({
  apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
}) => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isReindexingAll, setIsReindexingAll] = useState(false);
  const [reindexingIds, setReindexingIds] = useState<number[]>([]);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    setIsLoading(true);
    try {
      const response = await axios.get(`${apiUrl}/api/v1/documents`);
      setDocuments(response.data);
    } catch (error) {
      console.error('Error fetching documents:', error);
      toast.error('Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReindexDocument = async (documentId: number) => {
    setReindexingIds(prev => [...prev, documentId]);
    try {
      await axios.post(`${apiUrl}/api/v1/embeddings/reindex/${documentId}`);
      toast.success(`Document ${documentId} reindexing started`);
    } catch (error) {
      console.error(`Error reindexing document ${documentId}:`, error);
      toast.error(`Failed to reindex document ${documentId}`);
    } finally {
      // Remove from reindexing state after a delay to show feedback
      setTimeout(() => {
        setReindexingIds(prev => prev.filter(id => id !== documentId));
      }, 2000);
    }
  };

  const handleReindexAll = async () => {
    setIsReindexingAll(true);
    try {
      await axios.post(`${apiUrl}/api/v1/embeddings/reindex-all`);
      toast.success('Reindexing all documents started');
    } catch (error) {
      console.error('Error reindexing all documents:', error);
      toast.error('Failed to reindex all documents');
    } finally {
      // Show feedback for a moment
      setTimeout(() => {
        setIsReindexingAll(false);
      }, 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Reindex Documents</h2>
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            Reprocess documents to update their embeddings in the vector store.
          </p>
        </div>
        <button
          onClick={handleReindexAll}
          disabled={isReindexingAll || isLoading || documents.length === 0}
          className={`flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
                    ${(isReindexingAll || isLoading || documents.length === 0) ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          {isReindexingAll ? (
            <>
              <FaSpinner className="animate-spin mr-2" />
              <span>Processing...</span>
            </>
          ) : (
            <>
              <FaSync className="mr-2" />
              <span>Reindex All</span>
            </>
          )}
        </button>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-8">
          <FaSpinner className="animate-spin h-8 w-8 text-blue-500" />
        </div>
      ) : documents.length === 0 ? (
        <div className="text-center py-8 text-gray-500 dark:text-gray-400">
          No documents found in the database.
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
                  Title
                </th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                  URL
                </th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                  Chunks
                </th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-400">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200 dark:bg-gray-900 dark:divide-gray-700">
              {documents.map((doc) => (
                <tr key={doc.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-200">
                    {doc.id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-200">
                    {doc.title}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-blue-600 dark:text-blue-400 truncate max-w-xs">
                    <a href={doc.url} target="_blank" rel="noopener noreferrer" className="hover:underline">
                      {doc.url}
                    </a>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-200">
                    {doc.chunk_count}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm">
                    <button
                      onClick={() => handleReindexDocument(doc.id)}
                      disabled={reindexingIds.includes(doc.id)}
                      className={`inline-flex items-center px-3 py-1 border border-transparent text-xs leading-4 font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
                                ${reindexingIds.includes(doc.id) ? 'opacity-50 cursor-not-allowed' : ''}`}
                    >
                      {reindexingIds.includes(doc.id) ? (
                        <>
                          <FaSpinner className="animate-spin mr-1" />
                          <span>Processing...</span>
                        </>
                      ) : (
                        <>
                          <FaSync className="mr-1" />
                          <span>Reindex</span>
                        </>
                      )}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default ReindexPanel;