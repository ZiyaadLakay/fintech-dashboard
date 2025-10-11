/**
 * Authentication utilities and API client
 */

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface User {
  id: string;
  name: string;
  email: string;
  oauth_provider: string;
  profile_picture?: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
}

/**
 * Get user from cookie (not token - token is httpOnly)
 */
function getCookie(name: string): string | null {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop()?.split(';').shift() || null;
  return null;
}

/**
 * Get stored user from cookies
 */
export function getStoredUser(): User | null {
  const userId = getCookie('user_id');
  const userName = getCookie('user_name');
  const userEmail = getCookie('user_email');
  const userPicture = getCookie('user_picture');
  
  if (!userId || !userName) return null;
  
  // Remove quotes if present (cookie encoding issue)
  const cleanName = userName.replace(/^["']|["']$/g, '');
  const cleanEmail = userEmail ? userEmail.replace(/^["']|["']$/g, '') : '';
  const cleanPicture = userPicture ? userPicture.replace(/^["']|["']$/g, '') : '';
  
  return {
    id: userId,
    name: decodeURIComponent(cleanName),
    email: decodeURIComponent(cleanEmail),
    profile_picture: cleanPicture ? decodeURIComponent(cleanPicture) : undefined,
    oauth_provider: 'oauth'
  };
}

/**
 * Check if user has auth cookie
 * In production, access_token is set by backend on different domain,
 * so we check for user_id instead (which is set by frontend)
 */
export function hasAuthCookie(): boolean {
  return getCookie('user_id') !== null;
}

/**
 * Initiate OAuth login (redirects to backend)
 */
export function loginWithGoogle(): void {
  window.location.href = `${API_URL}/auth/login/google`;
}

export function loginWithGitHub(): void {
  window.location.href = `${API_URL}/auth/login/github`;
}

/**
 * Logout user (clears cookies on backend)
 */
export async function logout(): Promise<void> {
  try {
    await fetch(`${API_URL}/auth/logout`, {
      method: 'POST',
      credentials: 'include', // Send cookies
    });
  } catch (error) {
    console.error('Logout error:', error);
  }
}

/**
 * Fetch current user from backend
 */
export async function fetchCurrentUser(): Promise<User> {
  const response = await fetch(`${API_URL}/auth/me`, {
    credentials: 'include', // Send cookies
  });

  if (!response.ok) {
    throw new Error('Failed to fetch user');
  }

  return response.json();
}

/**
 * API client with authentication
 */
export class ApiClient {
  private baseURL: string;

  constructor() {
    this.baseURL = API_URL;
  }

  async get(endpoint: string): Promise<any> {
    const response = await fetch(`${this.baseURL}${endpoint}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include', // Send cookies automatically
    });

    if (response.status === 401) {
      // Token expired or invalid
      await logout();
      window.location.href = '/';
      throw new Error('Unauthorized');
    }

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async post(endpoint: string, data: any): Promise<any> {
    const response = await fetch(`${this.baseURL}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include', // Send cookies automatically
      body: JSON.stringify(data),
    });

    if (response.status === 401) {
      // Token expired or invalid
      await logout();
      window.location.href = '/';
      throw new Error('Unauthorized');
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || `API error: ${response.statusText}`);
    }

    return response.json();
  }
}

export const apiClient = new ApiClient();

