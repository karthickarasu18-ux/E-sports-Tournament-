import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import API from "../api";

export default function Register() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    username: "",
    email: "",
    password: "",
    role: "PLAYER",
  });

  const [error, setError] = useState("");

  const change = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      await API.post("/register/", form);
      alert("Registered successfully");
      navigate("/login");
    } catch (err) {
      setError(JSON.stringify(err.response?.data || err.message));
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-box">
        <h2>Register</h2>

        {error && <div className="alert alert-danger">{error}</div>}

        <form onSubmit={submit}>
          <input className="form-control mb-3" name="name" placeholder="Name" value={form.name} onChange={change} required />
          <input className="form-control mb-3" name="username" placeholder="Username" value={form.username} onChange={change} required />
          <input className="form-control mb-3" name="email" type="email" placeholder="Email" value={form.email} onChange={change} required />
          <input className="form-control mb-3" name="password" type="password" placeholder="Password" value={form.password} onChange={change} required />

          <select className="form-control mb-3" name="role" value={form.role} onChange={change}>
            <option value="PLAYER">Player</option>
            <option value="ADMIN">Admin</option>
          </select>

          <button className="btn btn-primary w-100">Register</button>
        </form>

        <p className="mt-3">
          Already have account? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  );
}