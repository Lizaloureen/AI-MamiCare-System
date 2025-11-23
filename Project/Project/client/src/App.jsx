import { BrowserRouter as Router, Routes, Route, NavLink } from "react-router-dom";
import { useCallback, useEffect, useState } from "react";
import CompanionPage from "./pages/CompanionPage";
import SupportToolkit from "./components/SupportToolkit";
import AuthGate from "./components/AuthGate";
import TwoFactorManager from "./components/TwoFactorManager";
import LandingPage from "./pages/Landing";
import ErrorBoundary from "./components/ErrorBoundary";
import Footer from "./components/Footer";
import {
  getAuthToken,
  initSession,
  setAuthToken as persistAuthToken,
  updateSession,
} from "./api";
import MamiCareLogo from "./assets/mamicare_logo.svg";

const LANGUAGE_STORAGE_KEY = "mamicare_language";
const USER_STORAGE_KEY = "mamicare_user_id";

const CONVERSATION_CACHE_KEY = "mamicare_conversation_cache_v1";

export default function App() {
  const [authToken, setAuthTokenState] = useState(() => getAuthToken());
  const [userId, setUserId] = useState(() => localStorage.getItem(USER_STORAGE_KEY));
  const [language, setLanguage] = useState(() => localStorage.getItem(LANGUAGE_STORAGE_KEY) || "en");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showTwoFactor, setShowTwoFactor] = useState(false);
  const [twoFactorMessage, setTwoFactorMessage] = useState("");

  const [conversationCache, setConversationCache] = useState(() => {
    if (typeof window === "undefined") {
      return {};
    }
    try {
      const raw = localStorage.getItem(CONVERSATION_CACHE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (error) {
      console.warn("Failed to restore conversation cache", error);
      return {};
    }
  });

  const updateConversationCache = useCallback((key, entries) => {
    if (!key) return;
    setConversationCache((prev) => {
      if (prev[key] === entries) {
        return prev;
      }
      const next = { ...prev, [key]: entries };
      if (typeof window !== "undefined") {
        try {
          localStorage.setItem(CONVERSATION_CACHE_KEY, JSON.stringify(next));
        } catch (cacheError) {
          console.warn("Unable to persist conversation cache", cacheError);
        }
      }
      return next;
    });
  }, []);

  useEffect(() => {
    async function ensureSession() {
      if (!authToken || userId) {
        return;
      }
      try {
        setLoading(true);
        const data = await initSession(null, language);
        localStorage.setItem(USER_STORAGE_KEY, data.user_id);
        setUserId(data.user_id);
        if (data.language) {
          setLanguage(data.language);
          localStorage.setItem(LANGUAGE_STORAGE_KEY, data.language);
        }
      } catch (err) {
        console.error(err);
        setError("Unable to start a session. Please refresh the page.");
      } finally {
        setLoading(false);
      }
    }
    ensureSession();
  }, [authToken, userId, language]);

  useEffect(() => {
    async function pushLanguageUpdate() {
      if (!authToken || !userId) return;
      try {
        await updateSession(userId, { language });
      } catch (err) {
        console.warn("Failed to update session language", err);
      }
    }
    pushLanguageUpdate();
  }, [authToken, language, userId]);

  const handleLanguageChange = (nextLanguage) => {
    setLanguage(nextLanguage);
    localStorage.setItem(LANGUAGE_STORAGE_KEY, nextLanguage);
  };

  const handleAuthenticated = (token) => {
    persistAuthToken(token);
    setAuthTokenState(token);
    setError("");
  };

  const handleLogout = () => {
    persistAuthToken(null);
    setAuthTokenState(null);
    setUserId(null);
    setError("");
    localStorage.removeItem(USER_STORAGE_KEY);
    setShowTwoFactor(false);
    setConversationCache({});
    if (typeof window !== "undefined") {
      localStorage.removeItem(CONVERSATION_CACHE_KEY);
    }
  };

  const conversationKey = userId ? `${userId}_${language}` : null;
  const cachedMessages = conversationKey ? conversationCache[conversationKey] || null : null;

  const renderProtected = (renderContent) => {
    if (!authToken) {
      return <AuthGate onAuthenticated={handleAuthenticated} />;
    }

    if (loading || !userId) {
      return (
        <div className="min-h-screen flex items-center justify-center">
          <p className="text-slate-600">Preparing your supportive space...</p>
        </div>
      );
    }

    if (error) {
      return (
        <div className="min-h-screen flex items-center justify-center">
          <p className="bg-red-50 text-red-700 px-4 py-3 rounded-2xl border border-red-200">{error}</p>
        </div>
      );
    }

    return (
      <div className="flex flex-col min-h-screen">
        <div className="flex-grow">
          <div className="max-w-6xl mx-auto px-4 md:px-6 py-6 w-full">
            <header className="flex items-center justify-between gap-4 bg-white rounded-3xl border border-rose-100 px-6 py-4 shadow-sm mb-6 flex-wrap">
              <div className="flex items-center gap-3">
                <img
                  src={MamiCareLogo}
                  alt="MamiCare – maternal wellbeing companion"
                  className="h-10 w-auto rounded-2xl bg-rose-50 p-1"
                />
                <div className="flex flex-col">
                  <h1 className="text-xl font-semibold text-slate-800 m-0">MamiCare</h1>
                  <p className="text-sm text-slate-600 m-0">Maternal wellbeing companion</p>
                </div>
              </div>
              <nav className="flex gap-2 items-center">
                <NavLink to="/" end className={({ isActive }) => isActive ? "px-4 py-2 rounded-full font-semibold bg-rose-400 text-white shadow-sm" : "px-4 py-2 rounded-full font-semibold text-slate-600 hover:bg-rose-50 transition"}>
                  Home
                </NavLink>
                <NavLink to="/companion" className={({ isActive }) => isActive ? "px-4 py-2 rounded-full font-semibold bg-rose-400 text-white shadow-sm" : "px-4 py-2 rounded-full font-semibold text-slate-600 hover:bg-rose-50 transition"}>
                  Companion
                </NavLink>
                <NavLink to="/support" className={({ isActive }) => isActive ? "px-4 py-2 rounded-full font-semibold bg-rose-400 text-white shadow-sm" : "px-4 py-2 rounded-full font-semibold text-slate-600 hover:bg-rose-50 transition"}>
                  Support Toolkit
                </NavLink>
              </nav>
              <div className="flex gap-2 items-center">
                <button
                  type="button"
                  className="inline-flex items-center justify-center rounded-full px-5 py-2 text-sm font-semibold text-white bg-emerald-500 hover:bg-emerald-600 transition shadow-sm"
                  onClick={() => {
                    setShowTwoFactor((prev) => !prev);
                    setTwoFactorMessage("");
                  }}
                >
                  {showTwoFactor ? "Hide 2FA" : "Manage 2FA"}
                </button>
                <button type="button" className="inline-flex items-center justify-center rounded-full px-5 py-2 text-sm font-semibold text-slate-600 bg-white border border-slate-200 hover:bg-slate-50 transition" onClick={handleLogout}>
                  Logout
                </button>
              </div>
            </header>

            <main className="flex flex-col gap-6 pb-6">
              {twoFactorMessage && <div className="bg-blue-50 text-blue-700 px-4 py-3 rounded-2xl text-sm">{twoFactorMessage}</div>}
              {showTwoFactor && (
                <TwoFactorManager
                  onEnabled={() => {
                    setTwoFactorMessage("Two-factor authentication is active for your account.");
                    setShowTwoFactor(false);
                  }}
                />
              )}

              {renderContent()}
            </main>
          </div>
        </div>
        <Footer />
      </div>
    );
  };

  return (
    <ErrorBoundary>
      <Router>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route
            path="/companion"
            element={renderProtected(() => (
              <CompanionPage
                userId={userId}
                language={language}
                onLanguageChange={handleLanguageChange}
                conversationKey={conversationKey}
                cachedMessages={cachedMessages}
                onCacheUpdate={updateConversationCache}
              />
            ))}
          />
          <Route
            path="/support"
            element={renderProtected(() => (
              <SupportToolkit 
                language={language} 
                onLanguageChange={handleLanguageChange}
                userId={userId}
              />
            ))}
          />
        </Routes>
      </Router>
    </ErrorBoundary>
  );
}
