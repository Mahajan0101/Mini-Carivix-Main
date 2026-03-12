import { useState, useEffect } from 'react';
import Navigation from './components/Navigation';
import CursorEffect from './components/CursorEffect';
import Home from './pages/Home';
import About from './pages/About';
import Features from './pages/Features';
import Pricing from './pages/Pricing';
import Profile from './pages/Profile';

import Login from './pages/Login';
import Signup from './pages/Signup';
import ForgotPassword from './pages/ForgotPassword';
import Documentation from './pages/Documentation';
import LoginHistory from './pages/LoginHistory';
import Blog from './pages/Blog';
import { authService, User } from './services/authService';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [showLandingOnHome, setShowLandingOnHome] = useState(false);
  const [showCommunityModal, setShowCommunityModal] = useState(false);

  useEffect(() => {
    const checkUser = async () => {
      try {
        const user = await authService.getCurrentUser();
        if (user) {
          setIsLoggedIn(true);
          setCurrentUser(user);
        }
      } catch (error) {
        console.error('Failed to fetch user', error);
      }
    };
    checkUser();
  }, []);

  const handleLogin = (user?: User) => {
    setIsLoggedIn(true);
    if (user) {
      setCurrentUser(user);
    } else {
      authService.getCurrentUser().then(u => setCurrentUser(u));
    }
    setCurrentPage('home');
    setShowLandingOnHome(false);
  };

  const executeLogout = () => {
    authService.logout();
    setIsLoggedIn(false);
    setCurrentUser(null);
    setCurrentPage('home');
    setShowLandingOnHome(true);
  };

  const handleLogout = () => {
    // @ts-ignore
    if (window.profileNavigationInterceptor) {
      // @ts-ignore
      window.profileNavigationInterceptor(executeLogout);
    } else {
      executeLogout();
    }
  };

  const executeNavigate = (page: string) => {
    setCurrentPage(page);
    if (page === 'home') {
      setShowLandingOnHome(true);
    } else {
      setShowLandingOnHome(false);
    }
  };

  const handleNavigate = (page: string) => {
    // @ts-ignore
    if (window.profileNavigationInterceptor) {
      // @ts-ignore
      window.profileNavigationInterceptor(() => executeNavigate(page));
    } else {
      executeNavigate(page);
    }
  };

  const handleShowCommunityModal = (show: boolean) => {
    // @ts-ignore
    if (show && window.profileNavigationInterceptor) {
      // @ts-ignore
      window.profileNavigationInterceptor(() => setShowCommunityModal(true));
    } else {
      setShowCommunityModal(show);
    }
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return (
          <Home
            isLoggedIn={isLoggedIn}
            forceLanding={showLandingOnHome}
            onOpenChat={() => {
              if (isLoggedIn) {
                setShowLandingOnHome(false);
              } else {
                setCurrentPage('login');
              }
            }}
          />
        );
      case 'about':
        return <About />;
      case 'features':
        return <Features />;
      case 'pricing':
        return <Pricing />;
      case 'blog':
        return <Blog />;
      case 'login':
        return <Login onLogin={handleLogin} onNavigate={handleNavigate} />;
      case 'signup':
        return <Signup onNavigate={handleNavigate} onLogin={handleLogin} />;
      case 'forgot-password':
        return <ForgotPassword onNavigate={handleNavigate} />;
      case 'profile':
        return isLoggedIn ? <Profile onNavigate={handleNavigate} /> : <Home isLoggedIn={false} />;
      case 'docs':
        return <Documentation onBack={() => handleNavigate('home')} />;
      case 'history':
        return isLoggedIn ? <LoginHistory onBack={() => handleNavigate('profile')} /> : <Home isLoggedIn={false} />;
      default:
        return (
          <Home
            isLoggedIn={isLoggedIn}
            forceLanding={showLandingOnHome}
            onOpenChat={() => {
              if (isLoggedIn) {
                setShowLandingOnHome(false);
              } else {
                setCurrentPage('login');
              }
            }}
          />
        );
    }
  };

  return (
    <div className="min-h-screen bg-gradient-mesh text-[var(--text-primary)] transition-colors duration-300 relative flex flex-col">
      <CursorEffect disabled={currentPage === 'home' && isLoggedIn && !showLandingOnHome} />
      <div className="fixed inset-0 w-full h-full pointer-events-none z-0">
        <div className="absolute top-[-10%] left-[-5%] w-[40%] h-[40%] bg-[#14b8a6]/10 rounded-full blur-[120px] animate-pulse"></div>
        <div className="absolute bottom-[-10%] right-[-5%] w-[40%] h-[40%] bg-[#0ea5e9]/10 rounded-full blur-[120px] animate-pulse delay-700"></div>
        <div className="absolute inset-0 bg-circuit-pattern opacity-[0.03] dark:opacity-[0.05]"></div>
        <div className="absolute inset-0 bg-dot-pattern opacity-[0.2] dark:opacity-[0.1]"></div>
      </div>

      <div className="relative z-10 flex flex-col min-h-screen">
        <Navigation
          currentPage={currentPage}
          onNavigate={handleNavigate}
          isLoggedIn={isLoggedIn}
          currentUser={currentUser}
          onLogout={handleLogout}
          showCommunityModal={showCommunityModal}
          setShowCommunityModal={handleShowCommunityModal}
        />
        {renderPage()}
      </div>
    </div>
  );
}

export default App;
