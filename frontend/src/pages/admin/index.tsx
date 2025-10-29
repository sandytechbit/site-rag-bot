import React, { useState } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { FaSpider, FaUpload, FaSync, FaChartBar } from 'react-icons/fa';
import CrawlerForm from '@/components/admin/CrawlerForm';
import FileUpload from '@/components/admin/FileUpload';
import ReindexPanel from '@/components/admin/ReindexPanel';
import AnalyticsPanel from '@/components/admin/AnalyticsPanel';

const AdminPanel: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'crawler' | 'upload' | 'reindex' | 'analytics'>('crawler');

  return (
    <>
      <Head>
        <title>Admin Panel - Site RAG Bot</title>
        <meta name="description" content="Admin panel for Site RAG Bot" />
      </Head>

      <div className="min-h-screen bg-gray-100 dark:bg-gray-900">
        <header className="bg-white dark:bg-gray-800 shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="flex justify-between items-center">
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                Site RAG Bot Admin
              </h1>
              <Link href="/" className="text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300">
                Back to Chat
              </Link>
            </div>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="bg-white dark:bg-gray-800 shadow rounded-lg overflow-hidden">
            <div className="border-b border-gray-200 dark:border-gray-700">
              <nav className="flex -mb-px">
                <button
                  onClick={() => setActiveTab('crawler')}
                  className={`py-4 px-6 flex items-center space-x-2 border-b-2 font-medium text-sm ${
                    activeTab === 'crawler'
                      ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'
                  }`}
                >
                  <FaSpider />
                  <span>Crawler</span>
                </button>
                <button
                  onClick={() => setActiveTab('upload')}
                  className={`py-4 px-6 flex items-center space-x-2 border-b-2 font-medium text-sm ${
                    activeTab === 'upload'
                      ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'
                  }`}
                >
                  <FaUpload />
                  <span>Upload</span>
                </button>
                <button
                  onClick={() => setActiveTab('reindex')}
                  className={`py-4 px-6 flex items-center space-x-2 border-b-2 font-medium text-sm ${
                    activeTab === 'reindex'
                      ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'
                  }`}
                >
                  <FaSync />
                  <span>Reindex</span>
                </button>
                <button
                  onClick={() => setActiveTab('analytics')}
                  className={`py-4 px-6 flex items-center space-x-2 border-b-2 font-medium text-sm ${
                    activeTab === 'analytics'
                      ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'
                  }`}
                >
                  <FaChartBar />
                  <span>Analytics</span>
                </button>
              </nav>
            </div>

            <div className="p-6">
              {activeTab === 'crawler' && <CrawlerForm />}
              {activeTab === 'upload' && <FileUpload />}
              {activeTab === 'reindex' && <ReindexPanel />}
              {activeTab === 'analytics' && <AnalyticsPanel />}
            </div>
          </div>
        </main>
      </div>
    </>
  );
};

export default AdminPanel;