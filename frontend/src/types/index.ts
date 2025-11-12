export interface ChatMessage {
  id: string;
  content: string;
  type: 'user' | 'assistant';
  sources?: string[];
  latency?: number;
  timestamp: string;
  isLoading?: boolean;
  feedbackSubmitted?: boolean;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
  latency: number;
  conversation_id: string;
  timestamp: string;
}

export interface ChatRequest {
  message: string;
  conversation_id?: string | null;
}

export interface Metrics {
  top_k_hit_rate: number;
  avg_latency: number;
  mttr_reduction: number;
  hallucination_rate: number;
  total_queries: number;
}

export interface UploadResponse {
  message: string;
  filename: string;
  chunks: number;
  timestamp: string;
}

export interface UploadedFile {
  filename: string;
  chunks: number;
  id?: string;
}

export interface FilesListResponse {
  files: UploadedFile[];
  count: number;
}

export interface FeedbackRequest {
  conversation_id: string;
  is_helpful: boolean;
  comment?: string;
}

export interface FeedbackResponse {
  message: string;
  conversation_id: string;
  is_helpful: boolean;
  timestamp: string;
}

