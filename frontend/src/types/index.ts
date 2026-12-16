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
  locked?: boolean;
  week_status?: string;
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
  active_week_number?: number;
  active_week_id?: number | null;
  active_week_status?: string;
  topics: TopicSummary[];
}

export interface CurriculumWeek {
  id: number;
  user_id: number;
  course_id: number;
  course_slug: string;
  week_number: number;
  title: string;
  outline_topics: { slug: string; title: string; difficulty: string; estimated_minutes: number }[];
  status: string;
  generation_version: number;
  idempotency_key: string;
  weekly_goal: string;
  weekly_additions: {
    assignment_title?: string;
    leetcode_recommendations?: { title: string; pattern: string; difficulty: string; url: string }[];
  };
  review_notes: string;
  generated_via: string;
  published_at: string | null;
  reviewed_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface CourseWeekHistory {
  course_id: number;
  course_slug: string;
  course_title: string;
  active_week: CurriculumWeek | null;
  completed_weeks: CurriculumWeek[];
  locked_weeks: {
    week_number: number;
    title: string;
    status: string;
    outline_topics: { slug: string; title: string }[];
  }[];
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

export interface MasterCurriculumItem {
  id: number;
  track_slug: string;
  track_title: string;
  category: string;
  topic_slug: string;
  title: string;
  description: string;
  order_index: number;
  difficulty: string;
  estimated_minutes: number;
  dependency_slugs: string[];
  linked_topic_id: number | null;
  linked_project_slug: string | null;
  status: string;
  unlocked: boolean;
  unmet_dependencies: string[];
}

export interface LearningPlan {
  id: number;
  plan_date: string;
  week_number?: number;
  curriculum_week_id?: number | null;
  curriculum_item_id: number | null;
  topic_id: number | null;
  subject: string;
  topic_title: string;
  adaptation_summary: string;
  weak_areas: string[];
  pending_topics: string[];
  completion_snapshot: Record<string, number>;
  generated_via: string;
  status: string;
  created_at: string;
}

export interface LessonExplanation {
  id: number;
  plan_id: number;
  topic_id: number | null;
  subject: string;
  topic: string;
  learning_objectives: string[];
  detailed_explanation: string;
  examples: { title: string; steps: string[]; output: string }[];
  important_formulas: { title: string; expression: string; note: string }[];
  python_implementation: string;
  c_implementation: string;
  python_c_comparison: { aspect: string; python: string; c: string }[];
  practice_questions: { question: string; hint: string; solution: string }[];
  gate_questions: { year: string; question: string; options: string[]; answer: string; explanation: string }[];
  interview_questions: { question: string; answer: string }[];
  major_project_task: {
    project_name: string;
    project_slug: string;
    module: string;
    task_title: string;
    description: string;
    deliverables: string[];
  };
  video_prompts: { python: string; c: string; aiml: string };
  daily_assessment: { question: string; options: string[]; correct_index: number; explanation: string }[];
  assessment_score: number | null;
  assessment_answers: number[] | null;
  generated_via: string;
  created_at: string;
}

export interface DailyPlanBundle {
  date?: string;
  plan: LearningPlan;
  lesson: LessonExplanation | null;
  tasks: DailyTask[];
}

export interface ScheduledJobLog {
  id: number;
  job_name: string;
  job_key: string;
  user_id: number | null;
  scheduled_for: string;
  timezone: string;
  status: string;
  attempt: number;
  details: Record<string, unknown>;
  error_message: string;
  started_at: string;
  finished_at: string | null;
}

export interface CodeTestCase {
  name: string;
  input_data: string;
  expected_output: string;
}

export interface CodeProblem {
  slug: string;
  title: string;
  topic: string;
  difficulty: string;
  problem_statement: string;
  starter_python: string;
  starter_c: string;
  test_cases: CodeTestCase[];
}

export interface TestResultItem {
  id: number;
  case_index: number;
  case_name: string;
  input_data: string;
  expected_output: string;
  actual_output: string;
  passed: boolean;
  execution_time_ms: number;
  error_message: string;
}

export interface AICodeReview {
  id: number;
  submission_id: number;
  overall_evaluation: string;
  score: number;
  correctness_verdict: string;
  time_complexity: string;
  space_complexity: string;
  bugs: string[];
  error_explanation: string;
  edge_cases: string[];
  language_practices: string[];
  optimization_suggestions: string[];
  improvement_suggestions: string[];
  optimized_solution: string;
  recommended_followup: {
    title: string;
    difficulty: string;
    topic: string;
    reason: string;
  };
  generated_via: string;
  created_at: string;
}

export interface CodeSubmission {
  id: number;
  user_id: number;
  topic_id: number | null;
  assignment_id: number | null;
  problem_slug: string | null;
  language: "python" | "c";
  problem_title: string;
  problem_statement: string;
  source_code: string;
  status: string;
  passed_cases: number;
  total_cases: number;
  execution_time_ms: number;
  stdout: string;
  stderr: string;
  sandbox_mode: string;
  created_at: string;
  test_results: TestResultItem[];
  ai_review: AICodeReview | null;
}

export interface DSAProblem {
  id: number;
  slug: string;
  title: string;
  platform: string;
  url: string;
  topic: string;
  pattern: string;
  difficulty: "Easy" | "Medium" | "Hard";
  summary: string;
  hints: string[];
  is_original: boolean;
  linked_code_slug: string | null;
}

export interface DSAAttempt {
  id: number;
  weekly_assignment_id: number;
  problem_id: number;
  problem_name: string;
  platform: string;
  url: string;
  topic: string;
  pattern: string;
  difficulty: string;
  attempts: number;
  accepted: boolean;
  time_taken_minutes: number;
  hints_used: number;
  review_status: "not_reviewed" | "needs_review" | "reviewed" | "mastered";
  notes: string;
  updated_at: string;
}

export interface WeeklyDSAAssignment {
  id: number;
  user_id: number;
  week_start: string;
  week_end: string;
  title: string;
  completed_topics: string[];
  weak_patterns: string[];
  difficulty_distribution: { easy: number; medium: number; hard: number };
  adaptation_notes: string;
  generated_via: string;
  status: string;
  created_at: string;
  attempts: DSAAttempt[];
}

export interface WeeklyProgressReport {
  id: number;
  user_id: number;
  week_start: string;
  week_end: string;
  summary_markdown: string;
  metrics: {
    tasks_completed?: number;
    tasks_total?: number;
    study_hours?: number;
    dsa_accepted?: number;
    dsa_total?: number;
    code_reviews_count?: number;
    difficulty_distribution?: { easy: number; medium: number; hard: number };
  };
  weak_patterns: string[];
  recommendations: string[];
  acceptance_rate: number;
  avg_review_score: number;
  generated_via: string;
  created_at: string;
}
