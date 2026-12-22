import api from "@/lib/axios";

export interface LearningProfile {
  id: number;
  user_id: number;
  available_hours_per_day: number;
  preferred_study_time: "early_morning" | "morning" | "afternoon" | "evening" | "late_night";
  learning_speed: "slow" | "medium" | "fast";
  difficulty_preference: "gradual" | "balanced" | "challenging";
  revision_frequency: "low" | "standard" | "high";
  daily_focus_capacity: number;
  session_duration_minutes: number;
  break_duration_minutes: number;
  created_at?: string;
  updated_at?: string;
}

export type LearningProfileUpdate = Partial<
  Omit<LearningProfile, "id" | "user_id" | "created_at" | "updated_at">
>;

export const getLearningProfile = async (): Promise<LearningProfile> => {
  const response = await api.get("/learning-profile/me");
  return response.data;
};

export const updateLearningProfile = async (
  data: LearningProfileUpdate
): Promise<LearningProfile> => {
  const response = await api.put("/learning-profile/me", data);
  return response.data;
};
