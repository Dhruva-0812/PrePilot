import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import ForgotPasswordPage from "./pages/ForgotPasswordPage";
import ResetPasswordPage from "./pages/ResetPasswordPage";
import VerifyEmailPage from "./pages/VerifyEmailPage";
import OnboardingPage from "./pages/OnboardingPage";
import AppLayout from "./components/layout/AppLayout";
import DashboardPage from "./pages/DashboardPage";
import LearningHubPage from "./pages/LearningHubPage";
import TopicStudioPage from "./pages/TopicStudioPage";
import AssignmentsPage from "./pages/AssignmentsPage";
import ProjectsPage from "./pages/ProjectsPage";
import AnalyticsPage from "./pages/AnalyticsPage";
import CalendarPage from "./pages/CalendarPage";
import ProfilePage from "./pages/ProfilePage";
import SettingsPage from "./pages/SettingsPage";
import DailyMissionPage from "./pages/DailyMissionPage";
import LessonViewerPage from "./pages/LessonViewerPage";
import CodeWorkspacePage from "./pages/CodeWorkspacePage";
import WeeklyDSAPage from "./pages/WeeklyDSAPage";
import WeeklyReportPage from "./pages/WeeklyReportPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--bg-main)]">
        <Loader2 className="h-8 w-8 animate-spin text-[#7865F5]" />
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />
            <Route path="/verify-email" element={<VerifyEmailPage />} />

            <Route
              path="/onboarding"
              element={
                <ProtectedRoute>
                  <OnboardingPage />
                </ProtectedRoute>
              }
            />

            <Route
              path="/app"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<Navigate to="/app/dashboard" replace />} />
              <Route path="dashboard" element={<DashboardPage />} />
              <Route path="daily-mission" element={<DailyMissionPage />} />
              <Route path="lesson" element={<LessonViewerPage />} />
              <Route path="lesson/:planId" element={<LessonViewerPage />} />
              <Route path="code-lab" element={<CodeWorkspacePage />} />
              <Route path="weekly-dsa" element={<WeeklyDSAPage />} />
              <Route path="weekly-report" element={<WeeklyReportPage />} />
              <Route path="learning-hub" element={<LearningHubPage />} />
              <Route
                path="gate-2027"
                element={
                  <LearningHubPage
                    filterCategories={["gate"]}
                    pageTitle="GATE CS 2027 Preparation"
                    pageSubtitle="All 11 GATE CS subjects with formula sheets, visual execution diagrams, and PYQs."
                  />
                }
              />
              <Route
                path="python-c"
                element={
                  <LearningHubPage
                    filterCategories={["python", "c"]}
                    pageTitle="Python + C Dual Track"
                    pageSubtitle="Master high-level Python architecture alongside low-level C memory and pointers."
                  />
                }
              />
              <Route
                path="dsa"
                element={
                  <LearningHubPage
                    filterCategories={["dsa"]}
                    pageTitle="DSA & Technical Interview Track"
                    pageSubtitle="14 structured modules from asymptotic complexity to graphs, DP, and segment trees."
                  />
                }
              />
              <Route
                path="aiml-lab"
                element={
                  <LearningHubPage
                    filterCategories={["aiml"]}
                    pageTitle="AI / ML Engineering Lab"
                    pageSubtitle="NumPy, Pandas, Linear Algebra, Supervised & Deep Learning, and FastAPI deployment."
                  />
                }
              />
              <Route path="topic/:slug" element={<TopicStudioPage />} />
              <Route path="assignments" element={<AssignmentsPage />} />
              <Route path="projects" element={<ProjectsPage />} />
              <Route path="analytics" element={<AnalyticsPage />} />
              <Route path="calendar" element={<CalendarPage />} />
              <Route path="profile" element={<ProfilePage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
