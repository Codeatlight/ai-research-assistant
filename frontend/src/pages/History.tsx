import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock, FileText, ArrowRight, Trash2 } from 'lucide-react';

const pastelColors = [
    'bg-neo-yellow',
    'bg-neo-purple',
    'bg-neo-blue',
    'bg-neo-pink'
];

const History: React.FC = () => {
  const navigate = useNavigate();
  const [recentPapers, setRecentPapers] = useState<{id: string, title: string}[]>([]);

  useEffect(() => {
      const saved = localStorage.getItem('uploadedPapers');
      if (saved) {
          setRecentPapers(JSON.parse(saved));
      }
  }, []);

  const handleDelete = (e: React.MouseEvent, idToRemove: string) => {
      e.stopPropagation();
      const updated = recentPapers.filter(p => p.id !== idToRemove);
      setRecentPapers(updated);
      localStorage.setItem('uploadedPapers', JSON.stringify(updated));
  };

  return (
    <div className="p-10 max-w-7xl mx-auto h-full overflow-y-auto w-full">
      <header className="mb-12">
        <div className="flex items-center gap-4 text-theme-muted mb-2">
           <Clock className="text-neo-blue" size={32} />
           <span className="font-bold text-xl tracking-tighter text-theme-text">Your Archive</span>
        </div>
        <h1 className="text-5xl font-extrabold mb-2 text-theme-text tracking-tight">Paper History</h1>
        <p className="text-lg text-gray-600 font-medium mt-2">All your previously uploaded and analyzed research papers.</p>
      </header>

      {recentPapers.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {recentPapers.map((paper, idx) => (
                  <div 
                      key={paper.id} 
                      onClick={() => navigate(`/paper/${paper.id}/summary`)}
                      className={`${pastelColors[idx % pastelColors.length]} neo-border neo-shadow rounded-3xl p-6 cursor-pointer hover:-translate-y-2 hover:neo-shadow-sm transition-all flex flex-col justify-between h-56`}
                  >
                      <div className="flex justify-between items-start">
                          <div>
                              <div className="bg-black text-white text-xs font-bold px-3 py-1 rounded-full inline-block mb-4">
                                  {paper.id.substring(0,8)}...
                              </div>
                              <h3 className="font-bold text-theme-text text-xl line-clamp-3 leading-tight">{paper.title}</h3>
                          </div>
                      </div>
                      <div className="flex justify-between items-end mt-4">
                          <div className="flex gap-3">
                              <div className="w-10 h-10 rounded-full bg-theme-card neo-border flex items-center justify-center font-bold text-xs"><FileText size={18}/></div>
                              <button 
                                  onClick={(e) => handleDelete(e, paper.id)}
                                  className="w-10 h-10 bg-theme-card text-theme-text rounded-full flex items-center justify-center neo-border hover:bg-red-500 hover:text-white transition-colors shrink-0 z-10"
                                  title="Delete from history"
                              >
                                  <Trash2 size={18} />
                              </button>
                          </div>
                          <div className="bg-neo-orange text-white px-5 py-2.5 rounded-full font-bold text-sm flex items-center gap-2 neo-border">
                              View Analysis <ArrowRight size={16} />
                          </div>
                      </div>
                  </div>
              ))}
          </div>
      ) : (
          <div className="bg-theme-card neo-border neo-shadow-sm rounded-3xl p-16 flex flex-col items-center justify-center text-center">
             <div className="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center neo-border mb-6">
                <Clock className="text-gray-400 w-12 h-12" />
             </div>
             <h2 className="text-2xl font-bold mb-4">No History Found</h2>
             <p className="text-gray-500 font-medium max-w-md mx-auto mb-8">You haven't uploaded any research papers yet. Head over to the Dashboard to get started.</p>
             <button 
                onClick={() => navigate('/dashboard')}
                className="bg-neo-yellow text-black px-8 py-4 rounded-full font-bold text-lg neo-border neo-shadow hover:-translate-y-1 transition-all"
             >
                Go to Dashboard
             </button>
          </div>
      )}
    </div>
  );
};

export default History;
