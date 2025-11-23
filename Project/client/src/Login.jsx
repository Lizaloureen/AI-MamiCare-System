import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import axios from "axios";
import { Input, Button, Card, CardBody, Typography } from "@material-tailwind/react";

export default function Login({ setToken }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [otpToken, setOtpToken] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Send login request
      const res = await axios.post("http://localhost:4000/login", {
        username,
        password,
        token: otpToken, // 2FA code
      });

      // Save token in localStorage and app state
      localStorage.setItem("token", res.data.token);
      setToken(res.data.token);

      // alert("Login successful ✅");
      navigate("/dashboard");
    } catch (err) {
      console.error(err);
      if (err.response && err.response.status === 401) {
        alert("Login failed ❌: Invalid credentials or 2FA code");
      } else {
        alert("Login failed ❌: Server error");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex justify-center items-center min-h-screen bg-gray-50">
      <Card className="w-96 shadow-xl">
        <CardBody>
          <Typography variant="h1" className="mb-6 text-center font-inter">
            Login
          </Typography>
          <form onSubmit={handleLogin}>
            <Typography className="text-left font-inter text-[14px] font-normal text-[#151314]">
              Phone Number
            </Typography>
            <Input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter phone number"
              required
            />

            <Typography className="text-left font-inter text-[14px] font-normal text-[#151314] mt-2">
              Password
            </Typography>
            <Input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              required
            />

            <Typography className="text-left font-inter text-[14px] font-normal text-[#151314] mt-2">
              2FA Code
            </Typography>
            <Input
              value={otpToken}
              onChange={(e) => setOtpToken(e.target.value)}
              placeholder="Enter code from Google Authenticator"
              required
            />

            <Button type="submit" className="blue-button mt-4 w-full" disabled={loading}>
              {loading ? "Signing in..." : "Sign In"}
            </Button>
          </form>

          <div className="mt-4 text-center">
            <Link to="/register" className="text-blue-500 underline">
              Don’t have an account? Register here
            </Link>
          </div>
        </CardBody>
      </Card>
    </div>
  );
}
// commit test 2
// commit test 23
