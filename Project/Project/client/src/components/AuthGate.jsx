import { useState } from "react";

import {
  loginUser,
  registerUser,
  setAuthToken,
  verifyTwoFactor,
} from "../api";

const initialLoginState = {
  email: "",
  password: "",
};

const initialRegisterState = {
  email: "",
  password: "",
  fullName: "",
};

export default function AuthGate({ onAuthenticated }) {
  const [mode, setMode] = useState("login"); // login | register | twoFactor
  const [loginForm, setLoginForm] = useState(initialLoginState);
  const [registerForm, setRegisterForm] = useState(initialRegisterState);
  const [twoFactorCode, setTwoFactorCode] = useState("");
  const [tempToken, setTempToken] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  const handleLoginChange = (event) => {
    const { name, value } = event.target;
    setLoginForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleRegisterChange = (event) => {
    const { name, value } = event.target;
    setRegisterForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleLoginSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");
    try {
      const result = await loginUser({
        email: loginForm.email.trim(),
        password: loginForm.password,
      });

      if (result.requires_2fa) {
        setTempToken(result.temp_token);
        setMode("twoFactor");
        setInfo("Enter the 6-digit code from your authenticator app.");
      } else if (result.access_token) {
        setAuthToken(result.access_token);
        onAuthenticated(result.access_token);
      } else {
        setError("Unexpected login response.");
      }
    } catch (err) {
      setError(err.message || "Unable to login. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");
    try {
      await registerUser({
        email: registerForm.email.trim(),
        password: registerForm.password,
        full_name: registerForm.fullName,
      });
      setInfo("Registration successful. Please login.");
      setMode("login");
      setRegisterForm(initialRegisterState);
    } catch (err) {
      setError(err.message || "Registration failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleTwoFactorSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");
    try {
      const result = await verifyTwoFactor({
        temp_token: tempToken,
        code: twoFactorCode.trim(),
      });

      if (result.access_token) {
        setAuthToken(result.access_token);
        onAuthenticated(result.access_token);
      } else {
        setError("Unexpected verification response.");
      }
    } catch (err) {
      setError(err.message || "Invalid code. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-rose-50 via-white to-emerald-50 flex items-center justify-center p-4">
      <div className="w-full max-w-md bg-white/95 rounded-3xl p-8 border border-rose-100 shadow-lg">
        <h1 className="text-2xl font-bold text-slate-800 m-0 mb-2">MamiCare Login</h1>
        <p className="text-sm text-slate-600 mb-4">
          Sign in to continue. You can register a dashboard account below, and enable two-factor authentication after your first login.
        </p>

        <div className="flex gap-3 mb-6">
          <button
            type="button"
            className={`flex-1 rounded-full border px-4 py-2 font-semibold transition ${
              mode === "login" 
                ? "bg-gradient-to-r from-rose-400 to-emerald-500 text-white border-transparent shadow-sm" 
                : "bg-rose-50 text-slate-800 border-rose-100"
            }`}
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              setMode("login");
              setError("");
              setInfo("");
            }}
          >
            Login
          </button>
          <button
            type="button"
            className={`flex-1 rounded-full border px-4 py-2 font-semibold transition ${
              mode === "register" 
                ? "bg-gradient-to-r from-rose-400 to-emerald-500 text-white border-transparent shadow-sm" 
                : "bg-rose-50 text-slate-800 border-rose-100"
            }`}
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              setMode("register");
              setError("");
              setInfo("");
            }}
          >
            Register
          </button>
        </div>

        {info && <div className="bg-blue-50 text-blue-700 px-4 py-3 rounded-2xl mb-4 text-sm">{info}</div>}
        {error && <div className="bg-red-50 text-red-700 px-4 py-3 rounded-2xl mb-4 text-sm">{error}</div>}

        {mode === "login" && (
          <form className="flex flex-col gap-4" onSubmit={handleLoginSubmit}>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Email
              <input
                type="email"
                name="email"
                value={loginForm.email}
                onChange={handleLoginChange}
                required
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Password
              <input
                type="password"
                name="password"
                value={loginForm.password}
                onChange={handleLoginChange}
                required
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <button type="submit" className="w-full rounded-full px-6 py-3 text-sm font-semibold text-white bg-rose-400 hover:bg-rose-500 transition shadow-sm" disabled={loading}>
              {loading ? "Signing in..." : "Login"}
            </button>
          </form>
        )}

        {mode === "register" && (
          <form className="flex flex-col gap-4" onSubmit={handleRegisterSubmit}>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Full Name (optional)
              <input
                type="text"
                name="fullName"
                value={registerForm.fullName}
                onChange={handleRegisterChange}
                placeholder="Jane Doe"
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Email
              <input
                type="email"
                name="email"
                value={registerForm.email}
                onChange={handleRegisterChange}
                required
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Password
              <input
                type="password"
                name="password"
                value={registerForm.password}
                onChange={handleRegisterChange}
                required
                minLength={8}
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <button type="submit" className="w-full rounded-full px-6 py-3 text-sm font-semibold text-white bg-rose-400 hover:bg-rose-500 transition shadow-sm" disabled={loading}>
              {loading ? "Creating..." : "Create Account"}
            </button>
          </form>
        )}

        {mode === "twoFactor" && (
          <form className="flex flex-col gap-4" onSubmit={handleTwoFactorSubmit}>
            <p className="text-sm text-slate-600">
              Enter the 6-digit code from your authenticator app to finish signing in.
            </p>
            <label className="flex flex-col gap-2 text-sm text-slate-700">
              Verification Code
              <input
                type="text"
                pattern="\d{6}"
                maxLength={6}
                value={twoFactorCode}
                onChange={(event) => setTwoFactorCode(event.target.value)}
                required
                inputMode="numeric"
                className="border border-rose-100 rounded-xl px-4 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-rose-300"
              />
            </label>
            <button type="submit" className="w-full rounded-full px-6 py-3 text-sm font-semibold text-white bg-rose-400 hover:bg-rose-500 transition shadow-sm" disabled={loading}>
              {loading ? "Verifying..." : "Verify"}
            </button>
            <button
              type="button"
              className="w-full rounded-full px-6 py-3 text-sm font-semibold text-slate-600 bg-white border border-slate-200 hover:bg-slate-50 transition"
              onClick={() => {
                setMode("login");
                setTwoFactorCode("");
                setTempToken("");
                setInfo("");
                setError("");
              }}
            >
              Back to login
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
