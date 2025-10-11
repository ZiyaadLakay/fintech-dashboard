import { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext.tsx';
import { User } from '@/lib/auth.ts';

/**
 * OAuth callback page
 * Receives token and user info from backend after successful OAuth
 */
export function AuthCallback() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { login } = useAuth();

  useEffect(() => {
    const error = searchParams.get('error');

    if (error) {
      // OAuth failed, redirect to login with error message
      console.error('OAuth error:', error);
      navigate('/?error=' + error);
      return;
    }

    // OAuth successful - user data is in cookies
    // Add a small delay to ensure cookies are set
    const timer = setTimeout(() => {
      // Helper to get cookie value
      const getCookie = (name: string) => {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop()?.split(';').shift() || null;
        return null;
      };

      const userId = getCookie('user_id');
      const userName = getCookie('user_name');
      const userEmail = getCookie('user_email');

      console.log('OAuth callback - cookies:', { userId, userName, userEmail });

      if (userId && userName) {
        // Remove quotes if present (cookie encoding issue)
        const cleanName = userName.replace(/^["']|["']$/g, '');
        const cleanEmail = userEmail ? userEmail.replace(/^["']|["']$/g, '') : '';
        
        const user: User = {
          id: userId,
          name: decodeURIComponent(cleanName),
          email: decodeURIComponent(cleanEmail),
          oauth_provider: 'oauth'
        };

        console.log('User found, logging in:', user);
        login(user);
        
        // Force redirect after state update
        console.log('Navigating to dashboard...');
        setTimeout(() => {
          navigate('/dashboard', { replace: true });
        }, 50);
      } else {
        console.error('No user data found in cookies');
        navigate('/?error=no_user_data');
      }
    }, 100);

    return () => clearTimeout(timer);
  }, [searchParams, navigate, login]);

  return (
    <div className="min-h-screen w-full flex items-center justify-center bg-gradient-to-br from-[#3B82F6] via-[#6366F1] to-[#9333EA]">
      <div className="text-center text-white">
        <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent mb-4"></div>
        <p className="text-lg">Completing sign in...</p>
      </div>
    </div>
  );
}

