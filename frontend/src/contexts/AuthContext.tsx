import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, getStoredUser, hasAuthCookie, fetchCurrentUser, logout as logoutAPI } from '@/lib/auth.ts';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (user: User) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check for auth cookie on mount
    const storedUser = getStoredUser();
    const hasAuth = hasAuthCookie();

    if (hasAuth && storedUser) {
      setUser(storedUser);
      setIsLoading(false);
      
      // In production with cross-domain setup, we can't verify the httpOnly cookie
      // from the backend, so we trust the user data stored in frontend cookies
      // The backend will still validate the access_token cookie on API requests
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = (newUser: User) => {
    setUser(newUser);
  };

  const logout = async () => {
    await logoutAPI();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,  // Simplified - if we have user, we're authenticated
        isLoading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

