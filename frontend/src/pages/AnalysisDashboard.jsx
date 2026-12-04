import { useParams } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { useAnalysis } from '../hooks/useAnalysis';
import DownloadReport from '../components/reports/DownloadReport';
import MatchScoreCard from '../components/dashboard/MatchScoreCard';
import SkillsComparison from '../components/dashboard/SkillsComparison';
import CategoryScoreChart from '../components/dashboard/CategoryScoreChart';
import MissingSkills from '../components/dashboard/MissingSkills';
import MatchedSkills from '../components/dashboard/MatchedSkills';
import ExperienceAnalysis from '../components/dashboard/ExperienceAnalysis';
import ProjectAnalysis from '../components/dashboard/ProjectAnalysis';
import ImprovementSuggestions from '../components/dashboard/ImprovementSuggestions';
import Loader from '../components/common/Loader';
import toast from 'react-hot-toast';

export default function AnalysisDashboard() {
  const { analysisId } = useParams();
  const { fetchAnalysis, analyzing, result, error } = useAnalysis();

  useEffect(() => {
    if (analysisId) {
      fetchAnalysis(analysisId);
    }
  }, [analysisId, fetchAnalysis]);

  if (analyzing && !result) return <Loader message="Analyzing your resume..." />;

  if (error) {
    return (
      <div className="max-w-4xl mx-auto py-8 px-4">
        <div className="card text-center py-12">
          <p className="text-red-600 font-semibold mb-2">{error}</p>
        </div>
      </div>
    );
  }

  if (!result) return <Loader message="Loading analysis..." />;

  const analysisData = result.analysis_data || {};

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
      <div className="flex justify-between items-start mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Analysis Results</h1>
          <p className="text-slate-600 text-sm">Analysis ID: {result.analysis_id || result.id}</p>
        </div>
        <DownloadReport analysisId={result.analysis_id || result.id} />
      </div>

      <MatchScoreCard score={result.total_score} />

      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <SkillsComparison
          matched={result.matched_skills}
          missing={result.missing_skills}
          related={result.related_skills}
        />
      </div>

      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <CategoryScoreChart categoryScores={result.category_scores} />
        </div>
        <div className="lg:col-span-1 space-y-6">
          <ExperienceAnalysis experienceData={analysisData.experience_matching} />
          <ProjectAnalysis projectData={analysisData.project_matching} />
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mb-8">
        <MissingSkills missingSkills={result.missing_skills} />
        <MatchedSkills matchedSkills={result.matched_skills} />
      </div>

      <ImprovementSuggestions suggestions={result.suggestions} />
    </div>
  );
}