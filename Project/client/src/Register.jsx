import { useState } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import { Input, Button, Card, CardBody, Typography } from "@material-tailwind/react";

export default function Register() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [qr, setQr] = useState(null);

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post("http://localhost:4000/register", {
        username,
        password,
      });
      setQr(res.data.qrCode);
      alert("Registration successful ✅. Scan QR in Google Authenticator.");
    } catch (err) {
      alert("Registration failed ❌");
    }
  };

  return (
    <div className="flex justify-center items-center min-h-screen bg-gray-50">
      <Card className="w-96 shadow-xl">
        <CardBody>
          <Typography variant="h1" className="mb-6 text-center">
            Register
          </Typography>
          <form onSubmit={handleRegister}>
            <Typography>Phone Number</Typography>
            <Input value={username} onChange={(e) => setUsername(e.target.value)} />
            <Typography>Password</Typography>
            <Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            <Button type="submit" className="blue-button mt-4">
              Register
            </Button>
            <div className="mt-4 text-center">
              <Link to="/login" className="text-blue-500 underline">
                 Already have an account? Login
              </Link>
            </div>
          </form>
          {qr && (
            <div className="mt-4 text-center">
              <Typography>Scan this QR in Google Authenticator:</Typography>
              <img src={qr} alt="QR Code" className="mx-auto mt-2" />
            </div>
          )}
        </CardBody>
      </Card>
    </div>
  );
}
// commit test 3
// commit test 24
