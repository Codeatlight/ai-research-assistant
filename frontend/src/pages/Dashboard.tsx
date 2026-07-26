import React, { useState, useRef } from 'react';
import { UploadCloud, Link as LinkIcon, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { API_BASE_URL } from '../config';


const Dashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'upload' | 'url'>('upload');
  const [url, setUrl] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [recentPapers, setRecentPapers] = useState<{id: string, title: string}[]>([]);

  React.useEffect(() => {
      const saved = localStorage.getItem('uploadedPapers');
      if (saved) {
          setRecentPapers(JSON.parse(saved));
      }
  }, []);

  const saveRecentPaper = (id: string, title: string) => {
      const updated = [{id, title}, ...recentPapers.filter(p => p.id !== id)].slice(0, 5);
      setRecentPapers(updated);
      localStorage.setItem('uploadedPapers', JSON.stringify(updated));
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setError('');
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/paper/upload`,formData,
      {headers: { 'Content-Type': 'multipart/form-data'}});
      const paperId = response.data.paper_id;
      saveRecentPaper(paperId, file.name);
      navigate(`/paper/${paperId}/summary`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload paper');
    } finally {
      setIsUploading(false);
    }
  };

  const handleUrlSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url) return;
    
    setIsUploading(true);
    setError('');

    const formData = new FormData();
    formData.append('arxiv_url', url);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/paper/upload`,formData);
      const paperId = response.data.paper_id;
      saveRecentPaper(paperId, url);
      navigate(`/paper/${paperId}/summary`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to process URL');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="p-10 max-w-7xl mx-auto h-full overflow-y-auto">
      <header className="mb-12">
        <div className="flex items-center gap-4 text-theme-muted mb-2">
           <span>Welcome to</span>
           <span className="font-bold text-neo-orange text-xl tracking-tighter">ResearchAI</span>
        </div>
        <h1 className="text-5xl font-extrabold mb-2 text-theme-text tracking-tight">My Papers</h1>
      </header>

      {/* Upload Section */}
      <div className="bg-theme-card rounded-3xl p-8 mb-12 neo-border neo-shadow">
        <div className="flex gap-4 mb-8">
          <button
            className={`px-6 py-2 font-bold text-lg rounded-full transition-all border-2 ${activeTab === 'upload' ? 'bg-neo-container text-white border-black dark:bg-theme-text dark:text-black dark:border-theme-border' : 'bg-gray-100 text-gray-600 border-transparent hover:border-black dark:bg-transparent dark:text-theme-muted dark:hover:border-theme-border'}`}
            onClick={() => setActiveTab('upload')}
          >
            Upload PDF
          </button>
          <button
            className={`px-6 py-2 font-bold text-lg rounded-full transition-all border-2 ${activeTab === 'url' ? 'bg-neo-container text-white border-black dark:bg-theme-text dark:text-black dark:border-theme-border' : 'bg-gray-100 text-gray-600 border-transparent hover:border-black dark:bg-transparent dark:text-theme-muted dark:hover:border-theme-border'}`}
            onClick={() => setActiveTab('url')}
          >
            arXiv Link
          </button>
        </div>
        
        {error && <div className="mb-6 p-4 text-theme-card bg-neo-orange rounded-xl neo-border font-bold">{error}</div>}

        {activeTab === 'upload' ? (
          <div>
            <input type="file" accept="application/pdf" ref={fileInputRef} onChange={handleFileUpload} className="hidden" />
            <div 
               className={`neo-border border-dashed rounded-2xl p-16 flex flex-col items-center justify-center bg-gray-50 hover:bg-gray-100 dark:bg-[#111111] dark:hover:bg-black transition-colors ${isUploading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`} 
               onClick={() => !isUploading && fileInputRef.current?.click()}
            >
              <div className="bg-neo-yellow neo-border neo-shadow-sm p-4 rounded-full mb-6">
                {isUploading ? <Loader2 className="w-10 h-10 text-theme-text animate-spin" /> : <UploadCloud className="w-10 h-10 text-theme-text" />}
              </div>
              <h3 className="text-2xl font-bold mb-2">{isUploading ? 'Uploading & Extracting...' : 'Click or drag file to upload'}</h3>
              <p className="text-theme-muted text-center max-w-md font-medium">Extract text, figures, and metadata automatically.</p>
            </div>
          </div>
        ) : (
          <form onSubmit={handleUrlSubmit} className="space-y-6">
            <div>
              <label className="block text-lg font-bold text-theme-text mb-2">Paper URL (arXiv)</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                  <LinkIcon className="h-6 w-6 text-gray-400" />
                </div>
                <input
                  type="url"
                  required
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  className="block w-full pl-12 pr-4 py-4 neo-border rounded-xl focus:ring-4 focus:ring-neo-yellow outline-none bg-theme-card text-theme-text text-lg font-medium transition-all"
                  placeholder="https://arxiv.org/abs/2103.00020"
                  disabled={isUploading}
                />
              </div>
            </div>
            <button type="submit" disabled={isUploading} className="w-full bg-neo-orange text-white font-bold text-xl py-4 rounded-xl neo-border neo-shadow hover:-translate-y-1 hover:neo-shadow-sm transition-all flex items-center justify-center gap-2">
              {isUploading && <Loader2 className="w-6 h-6 animate-spin" />}
              {isUploading ? 'Processing...' : 'Process Paper'}
            </button>
          </form>
        )}
      </div>

      {/* Recent Papers section removed as requested, now available in History */}
    </div>
  );
};

export default Dashboard;
