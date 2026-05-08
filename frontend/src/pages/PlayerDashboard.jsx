import { useEffect, useState } from "react";
import API from "../api";

export default function PlayerDashboard() {
  const [tournaments, setTournaments] = useState([]);

  const load = async () => {
    try {
      const res = await API.get("/tournaments/");
      setTournaments(res.data);
    } catch {
      alert("Error loading tournaments");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const join = async (id) => {
    try {
      await API.post("/register-tournament/", { tournament_id: id });
      alert("Joined tournament");
    } catch {
      alert("Already joined / error");
    }
  };

  return (
    <div className="container mt-4">
      <h2>Player Dashboard</h2>

      <div className="row">
        {tournaments.map((t) => (
          <div className="col-md-4 mb-3" key={t.id}>
            <div className="card p-3">
              <h5>{t.name}</h5>
              <p>{t.game}</p>
              <button className="btn btn-primary" onClick={() => join(t.id)}>
                Join
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}