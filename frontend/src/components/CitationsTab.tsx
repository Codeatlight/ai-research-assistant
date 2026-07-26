import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { API_BASE_URL } from '../config';
import { Quote, Loader2, Copy } from 'lucide-react';

interface CitationsTabProps {
  paperId: string;
}

const CitationsTab: React.FC<CitationsTabProps> = ({ paperId }) => {
  const [citations, setCitations] = useState<any>(null);
  const [loadingCitations, setLoadingCitations] = useState(false);

  useEffect(() => {
    const fetchCitations = async () => {
        if (citations || loadingCitations) return;
        setLoadingCitations(true);
        try {
            const res = await axios.get(`${API_BASE_URL}/api/paper/${paperId}/citations`);
            setCitations(res.data);
        } catch (e) {
            console.error(e);
        } finally {
            setLoadingCitations(false);
        }
    };
    fetchCitations();
  }, [paperId]);

  return (
    <div className="bg-neo-blue neo-border p-8 rounded-3xl neo-shadow-sm h-full flex flex-col">
      <h3 className="text-3xl font-black mb-6 shrink-0 flex items-center gap-3"><Quote size={32}/> Citation Generator</h3>
      <div className="flex-1 overflow-y-auto pr-2 pb-4 space-y-6">
        {loadingCitations ? (
            <div className="flex items-center text-theme-text font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Generating citations...</div>
        ) : citations ? (
            ['ieee', 'apa', 'mla', 'chicago', 'bibtex'].map(fmt => (
                <div key={fmt} className="bg-theme-card neo-border rounded-2xl p-5 relative group mt-4">
                    <h4 className="absolute -top-3 left-4 bg-black text-white font-bold text-xs px-3 py-1 rounded-full uppercase">{fmt}</h4>
                    <pre className="text-theme-text font-mono text-sm leading-relaxed mt-2 select-all whitespace-pre-wrap break-words">
                        {typeof citations[fmt] === 'object' ? JSON.stringify(citations[fmt], null, 2) : citations[fmt]}
                    </pre>
                    <button className="absolute top-4 right-4 text-gray-400 hover:text-theme-text transition-colors" title="Copy to clipboard" onClick={() => navigator.clipboard.writeText(typeof citations[fmt] === 'object' ? JSON.stringify(citations[fmt], null, 2) : citations[fmt])}>
                        <Copy size={18} />
                    </button>
                </div>
            ))
        ) : (
            <div className="text-theme-text font-medium">Failed to generate citations.</div>
        )}
      </div>
    </div>
  );
};

export default CitationsTab;
