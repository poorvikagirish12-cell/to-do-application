import axios from "axios";

const API_BASE = "http://localhost:8000/reviews";

export interface DailyReviewData {
  date: string;
  productivity_rating: number | null;
  mood: number | null;
  energy_level: number | null;
  stress_level: number | null;
  notes: string | null;
}

export interface DailyReviewUpdate {
  productivity_rating?: number;
  mood?: number;
  energy_level?: number;
  stress_level?: number;
  notes?: string;
}

export const getReview = async (date: string): Promise<DailyReviewData> => {
  const response = await axios.get(`${API_BASE}/${date}`);
  return response.data;
};

export const updateReview = async (date: string, data: DailyReviewUpdate): Promise<DailyReviewData> => {
  const response = await axios.put(`${API_BASE}/${date}`, data);
  return response.data;
};

export const getRecentReviews = async (limit: number = 7): Promise<DailyReviewData[]> => {
  const response = await axios.get(`${API_BASE}/?limit=${limit}`);
  return response.data;
};
