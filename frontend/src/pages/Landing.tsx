import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, ArrowRight, BookOpen, Layers } from 'lucide-react';

const Landing: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="flex-1 w-full bg-theme-card overflow-y-auto relative flex flex-col p-10">
      
      {/* Background Decor */}
      <div className="absolute top-10 right-10 w-64 h-64 bg-neo-yellow rounded-full blur-3xl opacity-30 pointer-events-none animate-blob"></div>
      <div className="absolute bottom-20 left-10 w-72 h-72 bg-neo-pink rounded-full blur-3xl opacity-20 pointer-events-none animate-blob [animation-delay:2s]"></div>

      {/* Header */}
      <header className="flex justify-between items-center mb-16 relative z-10">
        <div className="flex items-center gap-4">
           <div className="w-12 h-12 bg-neo-orange rounded-xl flex items-center justify-center neo-border shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
             <BookOpen className="text-theme-card" size={24} />
           </div>
           <h1 className="text-3xl font-extrabold tracking-tighter">ResearchAI</h1>
        </div>
      </header>

      {/* Hero Section */}
      <div className="flex-1 flex flex-col items-center justify-center text-center mt-12 mb-20 relative z-10 animate-fade-in-up">
        
        <div className="bg-neo-pink text-black font-bold px-4 py-1 rounded-full neo-border text-sm mb-8 transform -rotate-2 animate-float">
          <Sparkles className="inline-block w-4 h-4 mr-2" />
          Welcome to the future of reading papers
        </div>
        
        <h2 className="text-6xl md:text-8xl font-black mb-8 tracking-tight text-theme-text leading-tight opacity-0 animate-[fade-in-up_0.8s_ease-out_0.2s_forwards]">
          Supercharge your <br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-neo-orange to-neo-purple drop-shadow-sm">
            Literature Review
          </span>
        </h2>
        
        <p className="text-xl text-theme-text font-medium max-w-2xl mx-auto mb-12 leading-relaxed opacity-0 animate-[fade-in-up_0.8s_ease-out_0.4s_forwards]">
          Upload any research paper and let our AI agents instantly extract methodologies, highlight research gaps, map out datasets, and chat with you about the findings.
        </p>
        
        <div className="opacity-0 animate-[fade-in-up_0.8s_ease-out_0.6s_forwards]">
          <button 
             onClick={() => navigate('/dashboard')}
             className="group relative inline-flex items-center justify-center gap-3 bg-neo-yellow text-theme-text px-10 py-5 rounded-full font-black text-2xl neo-border neo-shadow hover:-translate-y-2 hover:neo-shadow-sm transition-all"
          >
             Get Started 
             <ArrowRight className="group-hover:translate-x-2 transition-transform" />
          </button>
        </div>

        {/* Feature Cards Showcase */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-20 w-full">
            <div className="bg-neo-blue p-8 rounded-3xl neo-border shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] text-left transform transition hover:-translate-y-2 hover:rotate-1 opacity-0 animate-[fade-in-up_0.8s_ease-out_0.8s_forwards]">
                <div className="w-12 h-12 bg-theme-card rounded-full neo-border flex items-center justify-center mb-6">
                    <Layers size={20} />
                </div>
                <h3 className="text-2xl font-bold mb-3">Smart Summaries</h3>
                <p className="font-medium text-gray-800">Instantly generate executive and technical summaries tailored to your reading level.</p>
            </div>
            <div className="bg-neo-purple p-8 rounded-3xl neo-border shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] text-left transform transition hover:-translate-y-2 hover:-rotate-1 md:-mt-8 opacity-0 animate-[fade-in-up_0.8s_ease-out_1.0s_forwards]">
                <div className="w-12 h-12 bg-theme-card rounded-full neo-border flex items-center justify-center mb-6">
                    <Sparkles size={20} />
                </div>
                <h3 className="text-2xl font-bold mb-3">AI Paper Chat</h3>
                <p className="font-medium text-gray-800">Ask complex questions about the methodology or datasets and get direct answers.</p>
            </div>
            <div className="bg-neo-pink p-8 rounded-3xl neo-border shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] text-left transform transition hover:-translate-y-2 hover:rotate-1 opacity-0 animate-[fade-in-up_0.8s_ease-out_1.2s_forwards]">
                <div className="w-12 h-12 bg-theme-card rounded-full neo-border flex items-center justify-center mb-6">
                    <BookOpen size={20} />
                </div>
                <h3 className="text-2xl font-bold mb-3">Find Gaps</h3>
                <p className="font-medium text-gray-800">Automatically identify opportunities for future research buried deep in the text.</p>
            </div>
        </div>
      </div>
    </div>
  );
};

export default Landing;
