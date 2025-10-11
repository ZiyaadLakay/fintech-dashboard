import { useEffect, useRef } from 'react';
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
  const hasProcessed = useRef(false);

  useEffect(() => {
    // Prevent processing multiple times
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const error = searchParams.get('error');

    if (error) {
      // OAuth failed, redirect to login with error message
      console.error('OAuth error:', error);
      navigate('/?error=' + error);
      return;
    }

    // Get user data from URL parameters (sent by backend)
    const userId = searchParams.get('user_id');
    const userName = searchParams.get('user_name');
    const userEmail = searchParams.get('user_email');
    const userPicture = searchParams.get('user_picture');
    const accessToken = searchParams.get('access_token');

    console.log('OAuth callback - URL Success:', { userName});

    if (userId && userName && accessToken) {
      const user: User = {
        id: userId,
        name: userName,
        email: userEmail || '',
        profile_picture: userPicture || undefined,
        oauth_provider: 'oauth'
      };

      console.log('User found, logging in:', user.name);
      
      // Store user data in cookies for persistence
      document.cookie = `user_id=${userId}; path=/; max-age=604800; ${window.location.protocol === 'https:' ? 'secure;' : ''}`;
      document.cookie = `user_name=${encodeURIComponent(userName)}; path=/; max-age=604800; ${window.location.protocol === 'https:' ? 'secure;' : ''}`;
      document.cookie = `user_email=${encodeURIComponent(userEmail || '')}; path=/; max-age=604800; ${window.location.protocol === 'https:' ? 'secure;' : ''}`;
      if (userPicture) {
        document.cookie = `user_picture=${encodeURIComponent(userPicture)}; path=/; max-age=604800; ${window.location.protocol === 'https:' ? 'secure;' : ''}`;
      }
      
      // Store access token in localStorage for persistence
      // Using localStorage instead of sessionStorage so user stays logged in across tabs
      localStorage.setItem('access_token', accessToken);
      
      login(user);
      
      // IMPORTANT: Immediately redirect to remove token from URL (security)
      // This prevents token from staying in browser history
      navigate('/dashboard', { replace: true });
    } else {
      console.error('No user data or token found in URL parameters');
      navigate('/?error=no_user_data');
    }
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

