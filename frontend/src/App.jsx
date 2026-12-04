import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import AnalyzeResume from './pages/AnalyzeResume';
import AnalysisDashboard from './pages/AnalysisDashboard';
import AnalysisHistory from './pages/AnalysisHistory';
import Settings from './pages/Settings';
import NotFound from './pages/NotFound';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/analyze" element={<AnalyzeResume />} />
        <Route path="/dashboard/:analysisId" element={<AnalysisDashboard />} />
        <Route path="/history" element={<AnalysisHistory />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;