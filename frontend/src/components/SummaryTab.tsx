import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { API_BASE_URL } from '../config';
import { Target, Share2, Loader2 } from 'lucide-react';

interface SummaryTabProps {
  paperId: string;
}

const SummaryTab: React.FC<SummaryTabProps> = ({ paperId }) => {
  const [executiveSummary, setExecutiveSummary] = useState<string>('');
  const [technicalSummary, setTechnicalSummary] = useState<string>('');
  const [loadingSummaries, setLoadingSummaries] = useState(false);
  const [errorMessage, setErrorMessage] = useState('Failed to generate summary.');

  useEffect(() => {
    const fetchSummaries = async () => {
      if (executiveSummary || technicalSummary || loadingSummaries) return;
      
      setLoadingSummaries(true);
      try {
          const execRes = await axios.post(`${API_BASE_URL}/api/summary/generate`, {paper_id: paperId, summary_type: "executive" });
          setExecutiveSummary(execRes.data.summary);
          
          const techRes = await axios.post(`${API_BASE_URL}/api/summary/generate`, { paper_id: paperId, summary_type: "technical" });
          setTechnicalSummary(techRes.data.summary);
      } catch (err) {
          console.error("Failed to generate summaries", err);
          if (axios.isAxiosError(err) && typeof err.response?.data?.detail === 'string') {
            setErrorMessage(err.response.data.detail);
          }
      } finally {
          setLoadingSummaries(false);
      }
    };
    
    fetchSummaries();
  }, [paperId]);

  return (
    <div className="space-y-6">
       <div className="bg-neo-purple neo-border p-8 rounded-3xl neo-shadow-sm">
          <h3 className="text-2xl font-black mb-4 flex items-center gap-3"><Target size={28}/> Executive Summary</h3>
          {loadingSummaries && !executiveSummary ? (
              <div className="flex items-center text-gray-800 font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Generating summary...</div>
          ) : (
              <p className="text-theme-text leading-relaxed font-medium whitespace-pre-wrap">{executiveSummary || errorMessage}</p>
          )}
       </div>
       <div className="bg-neo-blue neo-border p-8 rounded-3xl neo-shadow-sm">
          <h3 className="text-2xl font-black mb-4 flex items-center gap-3"><Share2 size={28}/> Technical Summary</h3>
          {loadingSummaries && !technicalSummary ? (
              <div className="flex items-center text-gray-800 font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Generating summary...</div>
          ) : (
              <div className="space-y-2 text-theme-text leading-relaxed font-medium whitespace-pre-wrap">
                  {technicalSummary || errorMessage}
              </div>
          )}
       </div>
    </div>
  );
};

export default SummaryTab;
