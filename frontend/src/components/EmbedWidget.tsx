import React, { useState } from 'react';
import axios from 'axios';
import { toast } from 'react-hot-toast';
import { FaSpinner, FaCheck, FaPaste } from 'react-icons/fa';

interface EmbedWidgetProps {
  apiUrl?: string;
}

const EmbedWidget: React.FC<EmbedWidgetProps> = ({ 
  apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
}) => {
  const [text, setText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [chunkIds, setChunkIds] = useState<number[]>([]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!text.trim()) {
      toast.error('Please enter some text to embed');
      return;
    }
    
    setIsLoading(true);
    setSuccess(false);
    
    try {
      const response = await axios.post(`${apiUrl}/api/v1/embeddings/embed-text`, {
        text: text.trim()
      });
      
      setChunkIds(response.data.chunk_ids);
      setSuccess(true);
      toast.success(`Successfully embedded text into ${response.data.chunk_ids.length} chunks`);
    } catch (error) {
      console.error('Error embedding text:', error);
      toast.error('Failed to embed text. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handlePaste = async () => {
    try {
      const clipboardText = await navigator.clipboard.readText();
      setText(clipboardText);
      toast.success('Text pasted from clipboard');
    } catch (error) {
      toast.error('Failed to read from clipboard');
      console.error('Clipboard error:', error);
    }
  };

  const resetForm = () => {
    setText('');
    setSuccess(false);
    setChunkIds([]);
  };

  return (
    <div className="embed-widget w-full max-w-2xl mx-auto bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-bold mb-4 text-gray-800 dark:text-white">Paste to Embed</h2>
      <p className="text-gray-600 dark:text-gray-300 mb-4">
        Paste any text to add it to the knowledge base for future retrieval.
      </p>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="relative">
          <textarea
            className="w-full h-64 p-4 border border-gray-300 dark:border-gray-600 rounded-lg 
                      focus:ring-2 focus:ring-blue-500 focus:border-transparent
                      bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            placeholder="Paste or type your text here..."
            value={text}
            onChange={(e) => setText(e.target.value)}
            disabled={isLoading}
          />
          <button
            type="button"
            onClick={handlePaste}
            className="absolute top-2 right-2 p-2 bg-gray-100 dark:bg-gray-600 rounded-md
                      hover:bg-gray-200 dark:hover:bg-gray-500 transition-colors"
            title="Paste from clipboard"
          >
            <FaPaste className="text-gray-600 dark:text-gray-300" />
          </button>
        </div>
        
        <div className="flex justify-between items-center">
          <div>
            {success && (
              <div className="text-green-600 dark:text-green-400 flex items-center gap-2">
                <FaCheck /> 
                <span>Successfully embedded into {chunkIds.length} chunks</span>
              </div>
            )}
          </div>
          
          <div className="flex gap-3">
            {success && (
              <button
                type="button"
                onClick={resetForm}
                className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-white 
                          rounded-md hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
              >
                Reset
              </button>
            )}
            
            <button
              type="submit"
              disabled={isLoading || !text.trim()}
              className={`px-4 py-2 bg-blue-600 text-white rounded-md 
                        hover:bg-blue-700 transition-colors flex items-center gap-2
                        ${(isLoading || !text.trim()) ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              {isLoading ? (
                <>
                  <FaSpinner className="animate-spin" /> 
                  <span>Processing...</span>
                </>
              ) : (
                'Embed Text'
              )}
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default EmbedWidget;