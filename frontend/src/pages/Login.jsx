import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import API from "../api";

export default function Login() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: "",
  });

  const [error, setError] = useState("");

  const change = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const res = await API.post("/login/", form);

      localStorage.setItem("access", res.data.access);
      localStorage.setItem("refresh", res.data.refresh);
      localStorage.setItem("user", JSON.stringify(res.data.user));

      if (res.data.user.role === "ADMIN") {
        navigate("/admin");
      } else {
        navigate("/player");
      }
    } catch (err) {
      setError(JSON.stringify(err.response?.data || err.message));
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-box">
        <h2>Login</h2>

        {error && <div className="alert alert-danger">{error}</div>}

        <form onSubmit={submit}>
          <input className="form-control mb-3" name="email" type="email" placeholder="Email" value={form.email} onChange={change} required />
          <input className="form-control mb-3" name="password" type="password" placeholder="Password" value={form.password} onChange={change} required />

          <button className="btn btn-success w-100">Login</button>
        </form>

        <p className="mt-3">
          No account? <Link to="/register">Register</Link>
        </p>
      </div>
    </div>
  );
}