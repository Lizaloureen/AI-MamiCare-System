import { useState } from "react";

import { enableTwoFactor, setupTwoFactor } from "../api";

export default function TwoFactorManager({ onEnabled }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [secret, setSecret] = useState("");
  const [otpauthUrl, setOtpauthUrl] = useState("");
  const [code, setCode] = useState("");
  const [qrUrl, setQrUrl] = useState("");

  const handleGenerate = async () => {
    setLoading(true);
    setError("");
    setInfo("");
    try {
      const result = await setupTwoFactor();
      setSecret(result.secret);
      setOtpauthUrl(result.otpauth_url);
      setQrUrl(
        `https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(
          result.otpauth_url
        )}`
      );
      setInfo("Scan the QR code (or enter the secret) in your authenticator app, then enter a code below.");
    } catch (err) {
      setError(err.message || "Unable to generate 2FA secret.");
    } finally {
      setLoading(false);
    }
  };

  const handleEnable = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");
    try {
      await enableTwoFactor({ code });
      setInfo("Two-factor authentication enabled successfully.");
      setSecret("");
      setOtpauthUrl("");
      setQrUrl("");
      setCode("");
      onEnabled?.();
    } catch (err) {
      setError(err.message || "Verification failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="two-factor-card card">
      <h2>Two-Factor Authentication</h2>
      <p className="support-note">
        Add a second layer of protection to your account by pairing an authenticator app with MamiCare.
      </p>

      {info && <div className="auth-info">{info}</div>}
      {error && <div className="auth-error">{error}</div>}

      <div className="two-factor-actions">
        <button
          type="button"
          className="btn secondary"
          onClick={handleGenerate}
          disabled={loading}
        >
          {loading ? "Generating..." : "Generate QR Code"}
        </button>
      </div>

      {secret && (
        <div className="two-factor-details">
          {qrUrl && (
            <div className="two-factor-qr">
              <img src={qrUrl} alt="Authenticator QR code" />
            </div>
          )}
          <p className="two-factor-secret">
            Secret: <code>{secret}</code>
          </p>
          <p className="two-factor-secret">
            otpauth URL: <code>{otpauthUrl}</code>
          </p>

          <form className="two-factor-form" onSubmit={handleEnable}>
            <label>
              Enter a 6-digit code
              <input
                type="text"
                pattern="\d{6}"
                maxLength={6}
                value={code}
                onChange={(event) => setCode(event.target.value)}
                required
                inputMode="numeric"
              />
            </label>
            <button type="submit" className="btn primary" disabled={loading}>
              {loading ? "Verifying..." : "Enable 2FA"}
            </button>
          </form>
        </div>
      )}
    </section>
  );
}
