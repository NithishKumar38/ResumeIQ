import { Navigate } from 'react-router-dom';

export default function ProtectedRoute({ children }) {
  // Authentication placeholder - allow access in MVP
  return <>{children}</>;
}