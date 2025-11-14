import type {
  ChatRequest,
  ChatResponse,
  Metrics,
  UploadResponse,
  FilesListResponse,
  FeedbackRequest,
  FeedbackResponse,
} from '../types';
// UploadedFile ---- removed from import statement
const API_BASE_URL = 'http://localhost:8000';
// import.meta.env.VITE_API_BASE_URL ||

export class ApiService {
  private static baseUrl = API_BASE_URL;

  static async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    const response = await fetch(`${this.baseUrl}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async uploadFile(file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${this.baseUrl}/api/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async getMetrics(): Promise<Metrics> {
    const response = await fetch(`${this.baseUrl}/api/metrics`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async listFiles(): Promise<FilesListResponse> {
    const response = await fetch(`${this.baseUrl}/api/files`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async deleteFile(filename: string): Promise<{ message: string }> {
    const encodedFilename = encodeURIComponent(filename);
    const response = await fetch(`${this.baseUrl}/api/files/${encodedFilename}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async submitFeedback(request: FeedbackRequest): Promise<FeedbackResponse> {
    const response = await fetch(`${this.baseUrl}/api/feedback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async registerUser(userData: {
    email: string;
    password: string;
    company_name: string;
    location: string;
    phone_number: string;
    role: string;
  }): Promise<{ message: string; user: any }> {
    const response = await fetch(`${this.baseUrl}/api/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  static async loginUser(email: string, password: string): Promise<{ message: string; user: any }> {
    const response = await fetch(`${this.baseUrl}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }
}

