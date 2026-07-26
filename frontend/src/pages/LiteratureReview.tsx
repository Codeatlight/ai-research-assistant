import React, { useState, useEffect } from 'react';
import { Sparkles, Loader2, Download } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../config';
import html2pdf from 'html2pdf.js';

const LiteratureReview: React.FC = () => {
  const [review, setReview] = useState<string>('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const cached = localStorage.getItem('literature_review_cache');
    if (cached) {
      setReview(cached);
    }
  }, []);

  const fetchReview = async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_BASE_URL}/api/literature/generate_all`);
      setReview(res.data.review);
      localStorage.setItem('literature_review_cache', res.data.review);
    } catch (err) {
      console.error(err);
      setReview("Error generating literature review.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-10 max-w-7xl mx-auto h-full overflow-y-auto print:p-0 print:max-w-none print:h-auto print:overflow-visible">
      <header className="mb-12 flex items-center justify-between print:hidden">
        <div>
           <h1 className="text-5xl font-black mb-2 text-theme-text tracking-tight flex items-center gap-4">
             <Sparkles className="text-neo-yellow w-10 h-10" /> 
             Literature Review
           </h1>
           <p className="text-lg text-gray-600 font-medium">Synthesizing insights from your uploaded papers.</p>
        </div>
        
        {review && (
           <button 
             onClick={() => {
               const element = document.getElementById('literature-content');
               if (element) {
                   const opt = {
                      margin: 1,
                      filename: 'Literature_Review.pdf',
                      image: {
                        type: 'jpeg' as const,
                        quality: 0.98,
                      },
                      html2canvas: {
                        scale: 2,
                      },
                      jsPDF: {
                        unit: 'in' as const,
                        format: 'letter' as const,
                        orientation: 'portrait' as const,
                      },
                    };
                 html2pdf().set(opt).from(element).save();
               }
             }}
             className="flex items-center gap-2 bg-neo-purple text-theme-text font-bold px-6 py-3 rounded-full neo-border neo-shadow hover:-translate-y-1 hover:neo-shadow-sm transition-all"
           >
             <Download size={20} /> Export to PDF
           </button>
        )}
      </header>

      <div className="bg-theme-card neo-border neo-shadow-sm rounded-3xl p-10 min-h-[400px] flex flex-col relative print:border-none print:shadow-none print:p-0 print:min-h-0">
        {loading ? (
            <div className="absolute inset-0 flex flex-col items-center justify-center bg-theme-card/80 rounded-3xl z-10 backdrop-blur-sm">
                <Loader2 className="w-16 h-16 text-theme-text animate-spin mb-4" />
                <p className="text-xl font-bold">Synthesizing across all papers...</p>
                <p className="text-theme-muted font-medium mt-2">This may take a minute depending on paper length.</p>
            </div>
        ) : review ? (
            <div id="literature-content" className="prose prose-lg max-w-none text-theme-text font-serif whitespace-pre-wrap leading-relaxed">
                {review}
            </div>
        ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-center">
                <div className="w-24 h-24 bg-neo-yellow neo-border rounded-full flex items-center justify-center mb-6">
                    <Sparkles className="w-12 h-12 text-theme-text" />
                </div>
                <h3 className="text-3xl font-black mb-4">No Review Generated</h3>
                <p className="text-theme-muted max-w-md mx-auto mb-8 font-medium text-lg">
                    Upload a few papers first, then return here to generate a comprehensive literature review identifying overarching themes and gaps.
                </p>
                <button 
                  onClick={fetchReview}
                  className="bg-neo-orange text-white px-8 py-4 rounded-xl font-bold text-xl neo-border neo-shadow hover:-translate-y-1 transition-all"
                >
                    Generate Review Now
                </button>
            </div>
        )}
      </div>
    </div>
  );
};

export default LiteratureReview;
