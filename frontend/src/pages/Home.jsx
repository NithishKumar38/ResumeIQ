import { Link } from 'react-router-dom';
import { Rocket, Zap, Shield, BarChart3 } from 'lucide-react';

export default function Home() {
  const features = [
    { icon: Rocket, label: 'AI-Powered Analysis', desc: 'LLM-driven resume evaluation using Google Gemini and RAG.' },
    { icon: Zap, label: 'Compatibility Score', desc: 'Deterministic scoring engine with explainable category breakdowns.' },
    { icon: Shield, label: 'Secure & Private', desc: 'Your documents are processed securely with Row Level Security.' },
    { icon: BarChart3, label: 'Skill Gap Analysis', desc: 'Identify matched, missing, and related skills with actionable suggestions.' },
  ];

  const steps = [
    { step: '1', title: 'Upload Resume', desc: 'Upload your PDF or DOCX resume.' },
    { step: '2', title: 'Add Job Description', desc: 'Paste or upload the job description.' },
    { step: '3', title: 'Analyze', desc: 'Get a compatibility score and improvement suggestions.' },
    { step: '4', title: 'Download Report', desc: 'Export your analysis as a PDF report.' },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <Link to="/" className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary-600 rounded flex items-center justify-center text-white font-bold">
                IQ
              </div>
              <span className="font-bold text-xl tracking-tight text-slate-900">ResumeIQ</span>
            </Link>
            <Link to="/analyze" className="btn-primary">
              Analyze Resume
            </Link>
          </div>
        </div>
      </nav>

      <header className="bg-primary-600 text-white py-16 lg:py-24 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <h1 className="text-4xl md:text-6xl font-bold leading-tight mb-6">
            Analyze Your Resume Against Any Job Description
          </h1>
          <p className="text-lg md:text-xl text-primary-100 mb-8 max-w-2xl">
            Get an AI-powered compatibility score out of 100, identify skill gaps,
            and receive personalized improvement suggestions using RAG and LLMs.
          </p>
          <Link to="/analyze" className="bg-white text-primary-600 px-8 py-4 rounded-lg font-bold hover:bg-primary-50 transition-colors">
            Start Analyzing
          </Link>
        </div>
      </header>

      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-2xl font-bold text-slate-900 mb-4">How It Works</h2>
            <p className="text-slate-600 max-w-2xl mx-auto">Simple, fast, and accurate resume analysis in four steps.</p>
          </div>
          <div className="grid md:grid-cols-4 gap-8">
            {steps.map((s) => (
              <div key={s.step} className="text-center">
                <div className="w-10 h-10 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center mx-auto mb-4 font-bold">
                  {s.step}
                </div>
                <h4 className="font-semibold text-slate-900 mb-2">{s.title}</h4>
                <p className="text-sm text-slate-600">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-16 bg-slate-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-2xl font-bold text-slate-900 mb-4">Features</h2>
            <p className="text-slate-600 max-w-2xl mx-auto">Everything you need to optimize your resume for any role.</p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((f) => (
              <div key={f.label} className="card p-6 text-center">
                <f.icon className="w-8 h-8 mx-auto mb-3 text-primary-600" />
                <h4 className="font-semibold text-slate-900 mb-2">{f.label}</h4>
                <p className="text-sm text-slate-600">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <footer className="bg-slate-900 text-slate-400 py-8 border-t border-slate-800 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-sm">&copy; 2026 ResumeIQ. AI-Powered Resume Analyzer.</p>
        </div>
      </footer>
    </div>
  );
}