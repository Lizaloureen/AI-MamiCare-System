const express = require("express");
const cors = require("cors");
const jwt = require("jsonwebtoken");
const bcrypt = require("bcrypt");
const mongoose = require("mongoose");
const speakeasy = require("speakeasy");
const qrcode = require("qrcode");

const app = express();
const PORT = 4000;
const SECRET_KEY = "MyMamiCareApp123";

app.use(cors());
app.use(express.json());

// Connect to MongoDB
mongoose.connect("mongodb://127.0.0.1:27017/mamicare", {
  useNewUrlParser: true,
  useUnifiedTopology: true,
})
.then(() => console.log("✅ Connected to MongoDB"))
.catch((err) => console.error("❌ MongoDB connection error:", err));

// User schema
const userSchema = new mongoose.Schema({
  username: { type: String, unique: true, required: true }, // phone number
  password: { type: String, required: true },
  otpSecret: { type: String }, // secret for HOTP
  counter: { type: Number, default: 0 },
});
const User = mongoose.model("User", userSchema);

// Registration route
app.post("/register", async (req, res) => {
  try {
    const { username, password } = req.body;

    const existingUser = await User.findOne({ username });
    if (existingUser) return res.status(400).json({ message: "User exists" });

    const hashedPassword = await bcrypt.hash(password, 10);

    // generate HOTP secret
    const secret = speakeasy.generateSecret({ name: `MyApp (${username})` });

    const newUser = new User({
      username,
      password: hashedPassword,
      otpSecret: secret.base32,
      counter: 0,
    });

    await newUser.save();

    // generate QR for Google Auth
    qrcode.toDataURL(secret.otpauth_url, (err, qr) => {
      if (err) return res.status(500).json({ message: "QR generation error" });
      res.status(201).json({
        message: "Registered successfully ✅",
        qrCode: qr, // show on frontend
        secret: secret.base32,
      });
    });
  } catch (err) {
    res.status(500).json({ message: "Server error" });
  }
});

// Login route with HOTP verification
app.post("/login", async (req, res) => {
  const { username, password, token } = req.body;

  const user = await User.findOne({ username });
  if (!user) return res.status(401).json({ message: "Invalid credentials" });

  const validPassword = await bcrypt.compare(password, user.password);
  if (!validPassword)
    return res.status(401).json({ message: "Invalid credentials" });

  // verify HOTP token
  const verified = speakeasy.hotp.verify({
    secret: user.otpSecret,
    encoding: "base32",
    token,
    counter: user.counter,
  });

  if (!verified) {
    return res.status(401).json({ message: "Invalid 2FA code ❌" });
  }

  // increment counter so each code is one-time
  user.counter += 1;
  await user.save();

  const jwtToken = jwt.sign({ userId: user._id }, SECRET_KEY, {
    expiresIn: "1h",
  });

  res.json({ token: jwtToken });
});

// Protected route
app.get("/protected", (req, res) => {
  const authHeader = req.headers["authorization"];
  const token = authHeader && authHeader.split(" ")[1];

  if (!token) return res.sendStatus(401);

  jwt.verify(token, SECRET_KEY, (err, user) => {
    if (err) return res.sendStatus(403);
    res.json({ message: "Authorized access ✅", user });
  });
});

app.listen(PORT, () =>
  console.log(`🚀 Server running on http://localhost:${PORT}`)
);
// commit test 19
// commit test 40

