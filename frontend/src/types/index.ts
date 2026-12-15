export interface UserPreferences {
  programming_experience: string;
  preferred_languages: string[];
  dsa_level: string;
  gate_status: string;
  placement_goals: string;
  learning_preferences: string[];
  daily_study_hours: number;
  theme: "dark" | "light";
  notifications_enabled: boolean;
  daily_reminder_time: string;
  onboarding_completed: boolean;
  roadmap_notes: string;
}

export interface User {
  id: number;
  full_name: string;
  email: string;
  education_level: string;
  learning_goals: string[];
  preferred_languages: string[];
  avatar_url: string;
  email_verified: boolean;
  current_phase: string;
  streak_days: number;
  created_at: string;
  preferences: UserPreferences | null;
}

export interface TopicSummary {
  id: number;
  path_id: number;
  slug: string;
  title: string;
  week_number: number;
  order_index: number;
  difficulty: string;
  estimated_minutes: number;
  prerequisites: string[];
  is_gate_relevant: boolean;
  status: string;
  completion_percent: number;
}

export interface LearningPath {
  id: number;
  slug: string;
  title: string;
  category: string;
  description: string;
  difficulty: string;
  estimated_hours: number;
  accent_color: string;
  completion_percent: number;
  topics: TopicSummary[];
}

export interface TopicDetail {
  id: number;
  path_id: number;
  path_slug: string;
  path_title: string;
  path_category: string;
  slug: string;
  title: string;
  week_number: number;
  order_index: number;
  difficulty: string;
  estimated_minutes: number;
  prerequisites: string[];
  learning_objectives: string[];
  introduction: string;
  explanation: string;
  formulas: { title: string; expression: string; note: string }[];
  diagram_spec: { type?: string; nodes?: string[]; category?: string };
  examples: { title: string; steps: string[]; output: string }[];
  python_code: string;
  c_code: string;
  py_vs_c_comparison: { aspect: string; python: string; c: string }[];
  time_complexity: string;
  space_complexity: string;
  common_mistakes: string[];
  practice_questions: { question: string; hint: string; solution: string }[];
  interview_questions: { question: string; answer: string }[];
  gate_pyqs: { year: string; question: string; options: string[]; answer: string; explanation: string }[];
  assessment: { question: string; options: string[]; correct_index: number; explanation: string }[];
  is_gate_relevant: boolean;
  progress_status: string;
  completion_percent: number;
  notes: string;
  assessment_score: number | null;
}

export interface VideoPrompt {
  id: number;
  topic_id: number;
  prompt_type: "python" | "c" | "aiml";
  prompt_text: string;
  saved: boolean;
  video_generated: boolean;
  regenerated_count: number;
  generated_via: string;
  updated_at: string;
}

export interface DailyTask {
  id: number;
  topic_id: number | null;
  scheduled_date: string;
  subject: string;
  title: string;
  topic_name: string;
  estimated_minutes: number;
  difficulty: string;
  status: "pending" | "in_progress" | "completed" | "needs_revision";
  notes: string;
  ai_rationale: string;
  is_ai_generated: boolean;
  reviewed_manually: boolean;
  completed_at: string | null;
}

export interface Assignment {
  id: number;
  topic_id: number | null;
  title: string;
  subject: string;
  description: string;
  instructions: string;
  difficulty: string;
  due_date: string;
  estimated_minutes: number;
  status: "not_started" | "in_progress" | "submitted" | "completed" | "needs_revision";
  submission_code: string;
  submission_text: string;
  submission_link: string;
  feedback: string;
  submitted_at: string | null;
  created_at: string;
}

export interface ProjectItem {
  id: number;
  slug: string;
  title: string;
  category: "major" | "python_mini" | "c_mini" | "aiml_mini";
  description: string;
  problem_statement: string;
  objectives: string[];
  required_concepts: string[];
  tools: string[];
  modules: { name: string; status: string; owner: string }[];
  milestones: { title: string; due: string; done: boolean }[];
  tasks: { id: string; title: string; done: boolean }[];
  bugs: { id: string; title: string; severity: string; resolved: boolean }[];
  github_url: string;
  screenshots: string[];
  status: "not_started" | "in_progress" | "completed";
  completion_percent: number;
  evaluation: string;
  updated_at: string;
}

export interface CalendarEvent {
  id: number;
  title: string;
  event_type: "schedule" | "deadline" | "mock_test" | "milestone" | "exam";
  subject: string;
  date: string;
  start_time: string;
  end_time: string;
  description: string;
  completed: boolean;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}
