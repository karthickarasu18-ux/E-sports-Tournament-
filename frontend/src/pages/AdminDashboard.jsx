import { useEffect, useState } from "react";
import API from "../api";

export default function AdminDashboard() {
  const [tournaments, setTournaments] = useState([]);
  const [users, setUsers] = useState([]);
  const [registrations, setRegistrations] = useState([]);
  const [matches, setMatches] = useState([]);
  const [leaderboard, setLeaderboard] = useState([]);

  const [tournamentForm, setTournamentForm] = useState({
    name: "",
    game: "",
    max_players: "",
    start_date: "",
    status: "Upcoming",
    rules: "",
  });

  const [matchForm, setMatchForm] = useState({
    tournament: "",
    player1: "",
    player2: "",
    match_date: "",
  });

  const loadData = async () => {
    try {
      const t = await API.get("/tournaments/");
      const u = await API.get("/users/");
      const r = await API.get("/registrations/");
      const m = await API.get("/matches/");
      const l = await API.get("/leaderboard/");

      setTournaments(t.data);
      setUsers(u.data.filter((x) => x.role === "PLAYER"));
      setRegistrations(r.data);
      setMatches(m.data);
      setLeaderboard(l.data);
    } catch (err) {
      alert("Failed to load admin dashboard");
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const createTournament = async (e) => {
    e.preventDefault();

    try {
      await API.post("/tournaments/", tournamentForm);
      alert("Tournament created successfully");

      setTournamentForm({
        name: "",
        game: "",
        max_players: "",
        start_date: "",
        status: "Upcoming",
        rules: "",
      });

      loadData();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || "Tournament create failed"));
    }
  };

  const deleteTournament = async (id) => {
    if (!confirm("Delete this tournament?")) return;

    try {
      await API.delete(`/tournaments/${id}/`);
      alert("Tournament deleted");
      loadData();
    } catch {
      alert("Delete failed");
    }
  };

  const createMatch = async (e) => {
    e.preventDefault();

    if (matchForm.player1 === matchForm.player2) {
      alert("Player 1 and Player 2 cannot be same");
      return;
    }

    try {
      await API.post("/matches/", matchForm);
      alert("Match created successfully");

      setMatchForm({
        tournament: "",
        player1: "",
        player2: "",
        match_date: "",
      });

      loadData();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || "Match create failed"));
    }
  };

  const updateResult = async (match) => {
    const p1 = prompt("Enter Player 1 Score", match.player1_score);
    const p2 = prompt("Enter Player 2 Score", match.player2_score);

    if (p1 === null || p2 === null) return;

    if (Number(p1) === Number(p2)) {
      alert("Scores cannot be equal");
      return;
    }

    const winner = Number(p1) > Number(p2) ? match.player1 : match.player2;

    try {
      await API.patch(`/matches/${match.id}/result/`, {
        player1_score: p1,
        player2_score: p2,
        winner: winner,
      });

      alert("Result updated");
      loadData();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || "Result update failed"));
    }
  };

  return (
    <div className="container mt-4">
      <h2 className="fw-bold mb-4">Admin Dashboard</h2>

      <div className="row">
        <div className="col-md-4">
          <div className="stat-card bg-primary text-white">
            <h3>{tournaments.length}</h3>
            <p>Tournaments</p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="stat-card bg-success text-white">
            <h3>{users.length}</h3>
            <p>Players</p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="stat-card bg-dark text-white">
            <h3>{matches.length}</h3>
            <p>Matches</p>
          </div>
        </div>
      </div>

      <div className="card p-4 mb-4">
        <h4>Create Tournament</h4>

        <form onSubmit={createTournament}>
          <div className="row">
            <div className="col-md-4">
              <input
                className="form-control mb-3"
                placeholder="Tournament Name"
                value={tournamentForm.name}
                onChange={(e) =>
                  setTournamentForm({ ...tournamentForm, name: e.target.value })
                }
                required
              />
            </div>

            <div className="col-md-3">
              <input
                className="form-control mb-3"
                placeholder="Game Title"
                value={tournamentForm.game}
                onChange={(e) =>
                  setTournamentForm({ ...tournamentForm, game: e.target.value })
                }
                required
              />
            </div>

            <div className="col-md-2">
              <input
                className="form-control mb-3"
                type="number"
                placeholder="Max Players"
                value={tournamentForm.max_players}
                onChange={(e) =>
                  setTournamentForm({
                    ...tournamentForm,
                    max_players: e.target.value,
                  })
                }
                required
              />
            </div>

            <div className="col-md-3">
              <input
                className="form-control mb-3"
                type="date"
                value={tournamentForm.start_date}
                onChange={(e) =>
                  setTournamentForm({
                    ...tournamentForm,
                    start_date: e.target.value,
                  })
                }
                required
              />
            </div>

            <div className="col-md-3">
              <select
                className="form-control mb-3"
                value={tournamentForm.status}
                onChange={(e) =>
                  setTournamentForm({
                    ...tournamentForm,
                    status: e.target.value,
                  })
                }
              >
                <option>Upcoming</option>
                <option>Ongoing</option>
                <option>Completed</option>
              </select>
            </div>

            <div className="col-md-7">
              <input
                className="form-control mb-3"
                placeholder="Rules"
                value={tournamentForm.rules}
                onChange={(e) =>
                  setTournamentForm({
                    ...tournamentForm,
                    rules: e.target.value,
                  })
                }
              />
            </div>

            <div className="col-md-2">
              <button className="btn btn-primary w-100">Create</button>
            </div>
          </div>
        </form>
      </div>

      <h4>All Tournaments</h4>

      <table className="table table-bordered bg-white">
        <thead>
          <tr>
            <th>Name</th>
            <th>Game</th>
            <th>Players</th>
            <th>Status</th>
            <th>Start Date</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          {tournaments.map((t) => (
            <tr key={t.id}>
              <td>{t.name}</td>
              <td>{t.game}</td>
              <td>
                {t.registered_count}/{t.max_players}
              </td>
              <td>{t.status}</td>
              <td>{t.start_date}</td>
              <td>
                <button
                  className="btn btn-danger btn-sm"
                  onClick={() => deleteTournament(t.id)}
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h4>Registered Players</h4>

      <table className="table table-striped table-bordered bg-white">
        <thead>
          <tr>
            <th>Player</th>
            <th>Email</th>
            <th>Tournament</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          {registrations.map((r) => (
            <tr key={r.id}>
              <td>{r.user_name}</td>
              <td>{r.user_email}</td>
              <td>{r.tournament_name}</td>
              <td>{r.status}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="card p-4 mb-4">
        <h4>Create Match Schedule</h4>

        <form onSubmit={createMatch}>
          <div className="row">
            <div className="col-md-3">
              <select
                className="form-control mb-3"
                value={matchForm.tournament}
                onChange={(e) =>
                  setMatchForm({ ...matchForm, tournament: e.target.value })
                }
                required
              >
                <option value="">Select Tournament</option>
                {tournaments.map((t) => (
                  <option value={t.id} key={t.id}>
                    {t.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="col-md-3">
              <select
                className="form-control mb-3"
                value={matchForm.player1}
                onChange={(e) =>
                  setMatchForm({ ...matchForm, player1: e.target.value })
                }
                required
              >
                <option value="">Player 1</option>
                {users.map((u) => (
                  <option value={u.id} key={u.id}>
                    {u.name} - {u.email}
                  </option>
                ))}
              </select>
            </div>

            <div className="col-md-3">
              <select
                className="form-control mb-3"
                value={matchForm.player2}
                onChange={(e) =>
                  setMatchForm({ ...matchForm, player2: e.target.value })
                }
                required
              >
                <option value="">Player 2</option>
                {users.map((u) => (
                  <option value={u.id} key={u.id}>
                    {u.name} - {u.email}
                  </option>
                ))}
              </select>
            </div>

            <div className="col-md-3">
              <input
                className="form-control mb-3"
                type="datetime-local"
                value={matchForm.match_date}
                onChange={(e) =>
                  setMatchForm({ ...matchForm, match_date: e.target.value })
                }
                required
              />
            </div>

            <div className="col-md-12">
              <button className="btn btn-dark">Create Match</button>
            </div>
          </div>
        </form>
      </div>

      <h4>Matches & Results</h4>

      <table className="table table-dark table-bordered">
        <thead>
          <tr>
            <th>Tournament</th>
            <th>Player 1</th>
            <th>Player 2</th>
            <th>Score</th>
            <th>Winner</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          {matches.map((m) => (
            <tr key={m.id}>
              <td>{m.tournament_name}</td>
              <td>{m.player1_name}</td>
              <td>{m.player2_name}</td>
              <td>
                {m.player1_score} - {m.player2_score}
              </td>
              <td>{m.winner_name || "Pending"}</td>
              <td>
                <button
                  className="btn btn-warning btn-sm"
                  onClick={() => updateResult(m)}
                >
                  Update Result
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h4>Leaderboard</h4>

      <table className="table table-bordered table-striped bg-white">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Player</th>
            <th>Tournament</th>
            <th>Wins</th>
            <th>Points</th>
            <th>Matches</th>
          </tr>
        </thead>

        <tbody>
          {leaderboard.map((l, index) => (
            <tr key={l.id}>
              <td>{index + 1}</td>
              <td>{l.player_name}</td>
              <td>{l.tournament_name}</td>
              <td>{l.wins}</td>
              <td>{l.points}</td>
              <td>{l.matches_played}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}