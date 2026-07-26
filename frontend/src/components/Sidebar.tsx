import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutGrid, 
  BarChart2, 
  AlignLeft, 
  MessageSquare, 
  GitPullRequest, 
  Target, 
  Database,
  BookOpen,
  Clock,
  Quote,
  Compass
} from 'lucide-react';

const Sidebar: React.FC = () => {
  const location = useLocation();
  const path = location.pathname;
  
  // Extract paper ID and tab if we are on a paper route
  const paperMatch = path.match(/\/paper\/([^\/]+)(?:\/([^\/]+))?/);
  const isPaperRoute = !!paperMatch;
  const urlPaperId = isPaperRoute ? paperMatch[1] : null;
  
  React.useEffect(() => {
    if (urlPaperId) {
      localStorage.setItem('lastPaperId', urlPaperId);
    }
  }, [urlPaperId]);

  const paperId = urlPaperId || localStorage.getItem('lastPaperId');
  const activeTab = isPaperRoute ? (paperMatch[2] || 'summary') : null;
  const showPaperIcons = !!paperId;

  const NavItem = ({ to, icon: Icon, isActive, tooltip }: any) => (
    <Link 
      to={to} 
      className={`relative group flex items-center justify-center w-14 h-14 rounded-2xl transition-all duration-200 ${
        isActive 
          ? 'bg-neo-yellow text-theme-text neo-shadow-sm border-2 border-black' 
          : 'text-gray-400 hover:text-theme-card hover:bg-gray-700'
      }`}
      title={tooltip}
    >
      <Icon size={24} strokeWidth={isActive ? 2.5 : 2} />
      
      {/* Tooltip */}
      <span className="absolute left-20 bg-theme-text text-theme-card text-sm font-bold px-3 py-1 rounded-md opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-50 pointer-events-none border border-theme-border">
        {tooltip}
      </span>
    </Link>
  );

  return (
    <aside className="w-24 bg-neo-container flex flex-col items-center py-8 z-10 border-r-2 border-black/20">
      <div className="mb-8">
        <Link to="/" className="w-12 h-12 bg-theme-card rounded-xl flex items-center justify-center neo-border hover:-translate-y-1 hover:neo-shadow-sm transition-all cursor-pointer">
          <BookOpen className="text-neo-container dark:text-theme-text" size={24} />
        </Link>
      </div>

      <nav className="flex-1 flex flex-col items-center gap-4 w-full overflow-y-auto overflow-x-hidden pb-4 custom-scrollbar">
        <NavItem 
          to="/dashboard" 
          icon={LayoutGrid} 
          isActive={path === '/dashboard'} 
          tooltip="My Papers" 
        />
        <NavItem 
          to="/history" 
          icon={Clock} 
          isActive={path === '/history'} 
          tooltip="History" 
        />


        {showPaperIcons && (
          <div className="w-full flex flex-col items-center gap-4 mt-8 pt-8 border-t border-gray-700">
            <NavItem 
              to={`/paper/${paperId}/summary`} 
              icon={AlignLeft} 
              isActive={activeTab === 'summary'} 
              tooltip="Smart Summaries" 
            />
            <NavItem 
              to={`/paper/${paperId}/chat`} 
              icon={MessageSquare} 
              isActive={activeTab === 'chat'} 
              tooltip="Paper Chat" 
            />
            <NavItem 
              to={`/paper/${paperId}/methodology`} 
              icon={GitPullRequest} 
              isActive={activeTab === 'methodology'} 
              tooltip="Methodology" 
            />
            <NavItem 
              to={`/paper/${paperId}/gaps`} 
              icon={Target} 
              isActive={activeTab === 'gaps'} 
              tooltip="Research Gaps" 
            />
            <NavItem 
              to={`/paper/${paperId}/datasets`} 
              icon={Database} 
              isActive={activeTab === 'datasets'} 
              tooltip="Datasets" 
            />
            <NavItem 
              to={`/paper/${paperId}/citations`} 
              icon={Quote} 
              isActive={activeTab === 'citations'} 
              tooltip="Citations" 
            />
            <NavItem 
              to={`/paper/${paperId}/recommendations`} 
              icon={Compass} 
              isActive={activeTab === 'recommendations'} 
              tooltip="Recommendations" 
            />
            <NavItem 
              to={`/paper/${paperId}/literature-review`} 
              icon={BarChart2} 
              isActive={activeTab === 'literature-review'} 
              tooltip="Literature Review" 
            />
          </div>
        )}
      </nav>
    </aside>
  );
};

export default Sidebar;
