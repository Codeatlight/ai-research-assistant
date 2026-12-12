import React from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { Moon, Sun } from 'lucide-react';
import Landing from './pages/Landing';
import Dashboard from './pages/Dashboard';
import PaperDetail from './pages/PaperDetail';
import LiteratureReview from './pages/LiteratureReview';
import History from './pages/History';
import Sidebar from './components/Sidebar';
import ServerStatus from './components/ServerStatus';
import { ThemeProvider, useTheme } from './context/ThemeContext';

const ThemeToggle = () => {
  const { isDark, toggleTheme } = useTheme();
  
  return (
    <button 
      onClick={toggleTheme}
      className="fixed bottom-6 right-6 z-50 w-12 h-12 bg-neo-container text-white rounded-full flex items-center justify-center neo-border neo-shadow-sm hover:-translate-y-1 transition-all cursor-pointer"
      title="Toggle Dark Mode"
    >
      {isDark ? <Sun size={24} /> : <Moon size={24} />}
    </button>
  );
};

const MainLayout = ({ children }: { children: React.ReactNode }) => {
  const location = useLocation();
  const isLanding = location.pathname === '/';

  if (isLanding) {
    return (
      <div className="min-h-screen w-full bg-theme-card text-theme-text flex flex-col transition-colors duration-300 relative">
        <ThemeToggle />
        {children}
      </div>
    );
  }

  return (
    <div className="h-screen w-full bg-neo-container text-theme-text flex overflow-hidden transition-colors duration-300">
      <Sidebar />
      <main className="flex-1 bg-theme-card flex flex-col relative overflow-hidden transition-colors duration-300">
        <ThemeToggle />
        {children}
      </main>
    </div>
  );
};

function AppContent() {
  return (
    <Router>
      <ServerStatus />
      <MainLayout>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/history" element={<History />} />
          <Route path="/paper/:id/:tab?" element={<PaperDetail />} />
          <Route path="/literature-review" element={<LiteratureReview />} />
        </Routes>
      </MainLayout>
    </Router>
  );
}

function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}

export default App;
