import { Link } from 'react-router-dom';
import { LayoutDashboard, FileText, History, Settings as SettingsIcon } from 'lucide-react';

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-slate-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-primary-600 rounded flex items-center justify-center text-white font-bold">
              IQ
            </div>
            <span className="font-bold text-xl tracking-tight text-slate-900">ResumeIQ</span>
          </Link>
          <div className="flex items-center gap-4">
            <Link to="/" className="btn-outline text-sm">
              <LayoutDashboard className="w-4 h-4 mr-2" /> Home
            </Link>
            <Link to="/analyze" className="btn-primary text-sm">
              <FileText className="w-4 h-4 mr-2" /> Analyze Resume
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}