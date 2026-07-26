import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Loader2, ArrowRight, Compass } from 'lucide-react';
import ChatInterface from '../components/ChatInterface';
import MethodologyVisualizer from '../components/MethodologyVisualizer';
import LiteratureReview from './LiteratureReview';
import SummaryTab from '../components/SummaryTab';
import CitationsTab from '../components/CitationsTab';
import axios from 'axios';
import { API_BASE_URL } from '../config';

const PaperDetail: React.FC = () => {
  const { id, tab } = useParams<{ id: string, tab?: string }>();
  const activeTab = tab || 'summary';
  
  const [metadata, setMetadata] = useState<any>(null);
  const [loadingMetadata, setLoadingMetadata] = useState(true);
  
  const [gaps, setGaps] = useState<string[]>([]);
  const [loadingGaps, setLoadingGaps] = useState(false);
  
  const [datasets, setDatasets] = useState<string[]>([]);
  const [relatedDatasets, setRelatedDatasets] = useState<string[]>([]);
  const [loadingDatasets, setLoadingDatasets] = useState(false);

  const [recommendations, setRecommendations] = useState<any>(null);
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);

  useEffect(() => {
    const fetchMetadata = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/paper/${id}/metadata`)
        setMetadata(response.data);
      } catch (err) {
        console.error("Failed to load metadata", err);
      } finally {
        setLoadingMetadata(false);
      }
    };
    fetchMetadata();
  }, [id]);
  
  useEffect(() => {
      if (activeTab === 'gaps') {
          fetchGaps();
      } else if (activeTab === 'datasets') {
          fetchDatasets();
      } else if (activeTab === 'recommendations') {
          fetchRecommendations();
      }
  }, [activeTab]);

  const fetchGaps = async () => {
      if (gaps.length > 0 || loadingGaps) return;
      setLoadingGaps(true);
      try {
          const res = await axios.get(`${API_BASE_URL}/api/paper/${id}/gaps`)
          setGaps(res.data.gaps);
      } catch (e) {
          console.error(e);
      } finally {
          setLoadingGaps(false);
      }
  };
  
  const fetchDatasets = async () => {
      if (datasets.length > 0 || relatedDatasets.length > 0 || loadingDatasets) return;
      setLoadingDatasets(true);
      try {
          const res = await axios.get(`${API_BASE_URL}/api/paper/${id}/datasets`)
          setDatasets(res.data.datasets || []);
          setRelatedDatasets(res.data.related_datasets || []);
      } catch (e) {
          console.error(e);
      } finally {
          setLoadingDatasets(false);
      }
  };

  const fetchRecommendations = async () => {
      if (recommendations || loadingRecommendations) return;
      setLoadingRecommendations(true);
      try {
          const res = await axios.get(`${API_BASE_URL}/api/paper/${id}/recommendations`)
          setRecommendations(res.data);
      } catch (e) {
          console.error(e);
      } finally {
          setLoadingRecommendations(false);
      }
  };

  const [visitedTabs, setVisitedTabs] = useState<Set<string>>(new Set([activeTab]));

  useEffect(() => {
    setVisitedTabs(prev => {
      const newSet = new Set(prev);
      newSet.add(activeTab);
      return newSet;
    });
  }, [activeTab]);

  return (
    <div className="flex h-full w-full overflow-hidden p-6 gap-6 bg-neo-bg/50">
      
      {/* Paper Viewer Side (Left) */}
      <div className="w-5/12 flex flex-col gap-4">
         <div className="bg-neo-yellow neo-border neo-shadow-sm rounded-3xl p-6 relative overflow-hidden">
            <div className="absolute top-4 right-4 bg-theme-card neo-border px-3 py-1 rounded-full text-xs font-bold">
                Paper Details
            </div>
            <h2 className="text-2xl font-extrabold break-words pr-24 leading-tight mb-2">{loadingMetadata ? "Loading..." : metadata?.title || "Unknown Title"}</h2>
            <p className="text-sm text-gray-800 font-medium break-words">{loadingMetadata ? "" : metadata?.authors || "Unknown Authors"}</p>
         </div>

         <div className="flex-1 bg-theme-card neo-border neo-shadow-sm rounded-3xl p-8 overflow-y-auto relative">
            <div className="absolute top-0 left-0 w-full h-8 bg-gradient-to-b from-theme-card to-transparent pointer-events-none z-10"></div>
            <div className="font-serif text-lg leading-relaxed text-theme-text whitespace-pre-wrap break-words mt-2">
               {loadingMetadata ? (
                   <div className="flex items-center justify-center h-full text-gray-400 mt-20">
                       <Loader2 className="w-10 h-10 animate-spin" />
                   </div>
               ) : (
                   <>{metadata?.text_preview || "No text available."}</>
               )}
            </div>
         </div>
      </div>

      {/* AI Features Side (Right) */}
      <div className="w-7/12 flex flex-col h-full bg-theme-card neo-border neo-shadow-sm rounded-3xl overflow-hidden relative">
        <div className="absolute top-4 right-4 bg-black text-white neo-border px-4 py-1 rounded-full text-sm font-bold z-10 capitalize">
            {activeTab.replace('-', ' ')}
        </div>
        
        <div className="flex-1 overflow-y-auto p-8">
          
          {visitedTabs.has('summary') && (
              <div className={activeTab === 'summary' ? 'block h-full' : 'hidden'}>
                  <SummaryTab paperId={id || ''} />
              </div>
          )}
          
          {visitedTabs.has('chat') && (
              <div className={activeTab === 'chat' ? 'block h-full' : 'hidden'}>
                  <ChatInterface paperId={id || ''} />
              </div>
          )}

          {visitedTabs.has('methodology') && (
              <div className={activeTab === 'methodology' ? 'block h-full' : 'hidden'}>
                  <MethodologyVisualizer paperId={id || ''} />
              </div>
          )}
          
          {visitedTabs.has('gaps') && (
             <div className={`${activeTab === 'gaps' ? 'flex' : 'hidden'} bg-neo-pink neo-border p-8 rounded-3xl neo-shadow-sm h-full flex-col`}>
                  <h3 className="text-3xl font-black mb-6 shrink-0">Research Gaps & Opportunities</h3>
                  <div className="flex-1 overflow-y-auto pr-2 pb-4">
                    {loadingGaps ? (
                        <div className="flex items-center text-theme-text font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Extracting gaps...</div>
                    ) : gaps.length > 0 ? (
                        <ul className="space-y-4">
                           {gaps.map((gap, i) => (
                               <li key={i} className="bg-theme-card text-theme-text neo-border p-4 rounded-xl font-medium flex gap-4 items-start">
                                  <ArrowRight className="shrink-0 mt-1" size={20} />
                                  <span>{gap}</span>
                               </li>
                           ))}
                        </ul>
                    ) : (
                        <div className="text-theme-text font-medium text-lg">No explicit research gaps identified.</div>
                    )}
                  </div>
               </div>
          )}
          
          {visitedTabs.has('datasets') && (
             <div className={`${activeTab === 'datasets' ? 'flex' : 'hidden'} bg-neo-yellow neo-border p-8 rounded-3xl neo-shadow-sm h-full flex-col`}>
                  <h3 className="text-3xl font-black mb-6 shrink-0">Datasets</h3>
                  <div className="flex-1 overflow-y-auto pr-2 pb-4 space-y-8">
                    {loadingDatasets ? (
                        <div className="flex items-center text-theme-text font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Extracting datasets...</div>
                    ) : (
                        <>
                            <div>
                                <h4 className="text-xl font-bold mb-4">Extracted from Paper</h4>
                                {datasets.length > 0 ? (
                                    <ul className="space-y-4">
                                       {datasets.map((ds, i) => (
                                           <li key={i} className="bg-theme-card text-theme-text neo-border p-4 rounded-xl font-bold text-lg flex items-center justify-between">
                                              <span className="break-words mr-2">{ds}</span>
                                              <div className="bg-black text-white px-3 py-1 rounded-full text-xs shrink-0 ml-4">Dataset</div>
                                           </li>
                                       ))}
                                    </ul>
                                ) : (
                                    <div className="text-theme-text font-medium">No datasets explicitly evaluated in this paper.</div>
                                )}
                            </div>
                            
                            <div>
                                <h4 className="text-xl font-bold mb-4">AI Recommended (Kaggle/HuggingFace)</h4>
                                {relatedDatasets.length > 0 ? (
                                    <ul className="space-y-4">
                                       {relatedDatasets.map((ds, i) => (
                                           <li key={i} className="bg-white text-black neo-border p-4 rounded-xl font-medium text-md flex items-center justify-between">
                                              <span className="break-words mr-2">
                                                  {typeof ds === 'object' && ds !== null 
                                                      ? `${(ds as any).name || (ds as any)['Dataset Name'] || ''} - ${(ds as any).description || (ds as any).Description || JSON.stringify(ds)}` 
                                                      : String(ds)}
                                              </span>
                                              <div className="bg-neo-blue text-black font-bold px-3 py-1 rounded-full text-xs shrink-0 ml-4">Suggestion</div>
                                           </li>
                                       ))}
                                    </ul>
                                ) : (
                                    <div className="text-theme-text font-medium">No external datasets recommended.</div>
                                )}
                            </div>
                        </>
                    )}
                  </div>
               </div>
          )}

          {visitedTabs.has('citations') && (
              <div className={activeTab === 'citations' ? 'block h-full' : 'hidden'}>
                  <CitationsTab paperId={id || ''} />
              </div>
          )}

          {visitedTabs.has('recommendations') && (
             <div className={`${activeTab === 'recommendations' ? 'flex' : 'hidden'} bg-neo-pink neo-border p-8 rounded-3xl neo-shadow-sm h-full flex-col`}>
                  <h3 className="text-3xl font-black mb-6 shrink-0 flex items-center gap-3"><Compass size={32}/> Paper Recommendations</h3>
                  <div className="flex-1 overflow-y-auto pr-2 pb-4 space-y-6">
                    {loadingRecommendations ? (
                        <div className="flex items-center text-theme-text font-bold"><Loader2 className="w-6 h-6 animate-spin mr-3" /> Finding related papers...</div>
                    ) : recommendations ? (
                        [
                            {key: 'similar', title: 'Similar Papers', color: 'bg-neo-blue'},
                            {key: 'opposing', title: 'Opposing Viewpoints', color: 'bg-neo-yellow'},
                            {key: 'survey', title: 'Survey & Review Papers', color: 'bg-neo-orange'},
                            {key: 'foundational', title: 'Foundational Work', color: 'bg-neo-purple'}
                        ].map(category => (
                            <div key={category.key} className="bg-theme-card neo-border rounded-2xl p-6 relative mt-6">
                                <div className={`absolute -top-4 left-6 ${category.color} text-black neo-border px-4 py-1.5 rounded-full text-sm font-black uppercase`}>
                                    {category.title}
                                </div>
                                <ul className="mt-4 space-y-3">
                                    {Array.isArray(recommendations[category.key]) && recommendations[category.key].map((rec: any, i: number) => (
                                        <li key={i} className="text-theme-text font-medium text-sm flex gap-3 items-start">
                                            <ArrowRight className="shrink-0 mt-0.5 text-gray-400" size={16} />
                                            <span>
                                                {typeof rec === 'object' && rec !== null
                                                    ? (rec.title ? <><span className="font-bold">{rec.title}</span> - {rec.reason || rec.description || ''}</> : JSON.stringify(rec))
                                                    : String(rec)
                                                }
                                            </span>
                                        </li>
                                    ))}
                                    {(!Array.isArray(recommendations[category.key]) || recommendations[category.key].length === 0) && (
                                        <li className="text-gray-500 font-medium text-sm italic">No recommendations found.</li>
                                    )}
                                </ul>
                            </div>
                        ))
                    ) : (
                        <div className="text-theme-text font-medium">Failed to generate recommendations.</div>
                    )}
                  </div>
               </div>
          )}
          {visitedTabs.has('literature-review') && (
              <div className={`${activeTab === 'literature-review' ? 'flex' : 'hidden'} h-full flex-col`}>
                  <LiteratureReview />
              </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PaperDetail;
