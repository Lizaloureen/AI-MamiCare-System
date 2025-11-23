import { useEffect, useState } from "react";
import axios from "axios";
import { Card, CardBody, Typography, Button } from "@material-tailwind/react";

export default function Dashboard() {
  const [message, setMessage] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("token");
    axios
      .get("http://localhost:4000/protected", {
        headers: { Authorization: `Bearer ${token}` },
      })
      .then((res) => setMessage(res.data.message))
      .catch(() => setMessage("Access denied ❌"));
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("token");
    window.location.reload();
  };

  return (
    <div className="flex justify-center items-center min-h-screen bg-gray-100">
      <Card className="w-96 shadow-xl">
        <CardBody className="flex flex-col gap-4">
          <Typography variant="h1" className="text-center">
            Dashboard
          </Typography>
          <Typography color="gray" className="text-center">
            {message}
          </Typography>
          <Button
            color="red"
            onClick={handleLogout}
            fullWidth
            className="blue-button"
          >
            Logout
          </Button>
        </CardBody>
      </Card>
    </div>
  );
}
// commit test 4
// commit test 25

