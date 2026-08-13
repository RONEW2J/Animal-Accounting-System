import { useEffect, useMemo, useState } from "react";
import { api, initToken, setToken } from "./api";

const endpoints = {
  animalTypes: "/animal-types",
  breeds: "/breeds",
  animals: "/animals",
  weightings: "/weightings",
};

function CrudPanel({ title, rows, fields, readonlyColumns = [], onCreate, onUpdate, onDelete }) {
  const [createData, setCreateData] = useState({});
  const [editData, setEditData] = useState({});

  return (
    <section className="panel">
      <h2>{title}</h2>
      <div className="form-row">
        {fields.map((f) => (
          <label key={`${title}-create-${f.name}`}>
            {f.label}
            <input
              type={f.type || "text"}
              value={createData[f.name] ?? ""}
              onChange={(e) => setCreateData((s) => ({ ...s, [f.name]: e.target.value }))}
            />
          </label>
        ))}
        <button onClick={() => onCreate(createData)}>Add</button>
      </div>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            {fields.map((f) => (
              <th key={`${title}-h-${f.name}`}>{f.label}</th>
            ))}
            {readonlyColumns.map((c) => (
              <th key={`${title}-h-readonly-${c.name}`}>{c.label}</th>
            ))}
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              {fields.map((f) => (
                <td key={`${title}-${r.id}-${f.name}`}>
                  <input
                    type={f.type || "text"}
                    value={(editData[r.id]?.[f.name] ?? r[f.name] ?? "").toString()}
                    onChange={(e) =>
                      setEditData((s) => ({
                        ...s,
                        [r.id]: { ...(s[r.id] || r), [f.name]: e.target.value },
                      }))
                    }
                  />
                </td>
              ))}
              {readonlyColumns.map((c) => (
                <td key={`${title}-${r.id}-readonly-${c.name}`}>
                  {c.render ? c.render(r) : (r[c.name] ?? "")}
                </td>
              ))}
              <td className="actions">
                <button onClick={() => onUpdate(r.id, editData[r.id] || r)}>Save</button>
                <button className="danger" onClick={() => onDelete(r.id)}>
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

export default function App() {
  const [token, setTokenState] = useState(initToken());
  const [me, setMe] = useState(null);
  const [loginForm, setLoginForm] = useState({ login: "", password: "" });
  const [registerForm, setRegisterForm] = useState({ login: "", email: "", password: "" });
  const [activationLink, setActivationLink] = useState("");
  const [message, setMessage] = useState("");

  const [animalTypes, setAnimalTypes] = useState([]);
  const [breeds, setBreeds] = useState([]);
  const [animals, setAnimals] = useState([]);
  const [weightings, setWeightings] = useState([]);
  const [users, setUsers] = useState([]);

  const isAdmin = me?.role === "admin";

  async function loadAll() {
    const [t, b, a, w] = await Promise.all([
      api.get(endpoints.animalTypes),
      api.get(endpoints.breeds),
      api.get(endpoints.animals),
      api.get(endpoints.weightings),
    ]);
    setAnimalTypes(t.data);
    setBreeds(b.data);
    setAnimals(a.data);
    setWeightings(w.data);

    if (isAdmin) {
      const u = await api.get("/admin/users");
      setUsers(u.data);
    }
  }

  useEffect(() => {
    if (!token) {
      setMe(null);
      return;
    }
    api
      .get("/auth/me")
      .then((r) => setMe(r.data))
      .catch(() => {
        setToken(null);
        setTokenState(null);
      });
  }, [token]);

  useEffect(() => {
    if (!me) return;
    loadAll().catch((e) => setMessage(e.response?.data?.detail || String(e)));
  }, [me]);

  async function login() {
    try {
      const res = await api.post("/auth/login", loginForm);
      setToken(res.data.access_token);
      setTokenState(res.data.access_token);
      setMessage("Logged in");
    } catch (e) {
      setMessage(e.response?.data?.detail || String(e));
    }
  }

  async function register() {
    try {
      const res = await api.post("/auth/register", registerForm);
      setActivationLink(res.data.activation_link);
      setMessage(res.data.message);
    } catch (e) {
      setMessage(e.response?.data?.detail || String(e));
    }
  }

  async function activate() {
    if (!activationLink) return;
    try {
      await api.get(activationLink.replace("http://localhost:8000/api", ""), {
        baseURL: "http://localhost:8000",
      });
      setMessage("User activated");
    } catch (e) {
      setMessage(e.response?.data?.detail || String(e));
    }
  }

  function logout() {
    setToken(null);
    setTokenState(null);
    setMe(null);
    setMessage("Logged out");
  }

  const animalTypeById = useMemo(() => {
    const map = new Map();
    for (const row of animalTypes) {
      map.set(row.id, row);
    }
    return map;
  }, [animalTypes]);

  const breedById = useMemo(() => {
    const map = new Map();
    for (const row of breeds) {
      map.set(row.id, row);
    }
    return map;
  }, [breeds]);

  const animalById = useMemo(() => {
    const map = new Map();
    for (const row of animals) {
      map.set(row.id, row);
    }
    return map;
  }, [animals]);

  const userById = useMemo(() => {
    const map = new Map();
    for (const row of users) {
      map.set(row.id, row);
    }
    return map;
  }, [users]);

  const baseFields = useMemo(
    () => ({
      animalTypes: [{ name: "name", label: "Name" }],
      breeds: [
        { name: "name", label: "Name" },
        { name: "animal_type_id", label: "Animal Type ID", type: "number" },
      ],
      animals: [
        { name: "inventory_number", label: "Inventory #" },
        { name: "sex", label: "Sex" },
        { name: "name", label: "Name" },
        { name: "arrival_date", label: "Arrival Date", type: "date" },
        { name: "arrival_age_months", label: "Arrival Age (months)", type: "number" },
        { name: "breed_id", label: "Breed ID", type: "number" },
        { name: "parent_id", label: "Parent ID", type: "number" },
      ],
      weightings: [
        { name: "animal_id", label: "Animal ID", type: "number" },
        { name: "weighting_date", label: "Date", type: "date" },
        { name: "weight_kg", label: "Weight (kg)", type: "number" },
        ...(isAdmin ? [{ name: "owner_user_id", label: "User ID", type: "number" }] : []),
      ],
    }),
    [isAdmin]
  );

  async function createRow(endpoint, data) {
    await api.post(endpoint, normalizeData(data));
    await loadAll();
  }

  async function updateRow(endpoint, id, data) {
    await api.put(`${endpoint}/${id}`, normalizeData(data));
    await loadAll();
  }

  async function deleteRow(endpoint, id) {
    await api.delete(`${endpoint}/${id}`);
    await loadAll();
  }

  function normalizeData(data) {
    const out = { ...data };
    for (const [k, v] of Object.entries(out)) {
      if (v === "") {
        out[k] = null;
      }
      if (["animal_type_id", "breed_id", "parent_id", "animal_id", "arrival_age_months", "owner_user_id"].includes(k) && out[k] !== null) {
        out[k] = Number(out[k]);
      }
      if (k === "weight_kg" && out[k] !== null) {
        out[k] = Number(out[k]);
      }
    }
    return out;
  }

  async function toggleUser(user) {
    await api.patch(`/admin/users/${user.id}/toggle`);
    await loadAll();
  }

  async function seedMockData() {
    const res = await api.post("/admin/seed-mock");
    const payload = res.data;
    if (payload.created) {
      setMessage(
        `Mock data created: types=${payload.animal_types}, breeds=${payload.breeds}, animals=${payload.animals}, weightings=${payload.weightings}`
      );
    } else {
      setMessage("Mock data skipped: animals already exist");
    }
    await loadAll();
  }

  return (
    <div className="app">
      <header>
        <h1>Animal Accounting System</h1>
        <p>Техзадание: CRUD, роли, активация, ограничение Weighting по пользователю</p>
      </header>

      <div className="message">{message}</div>

      {!token ? (
        <section className="auth-grid">
          <div className="panel">
            <h2>Login</h2>
            <label>
              Username
              <input value={loginForm.login} onChange={(e) => setLoginForm((s) => ({ ...s, login: e.target.value }))} />
            </label>
            <label>
              Password
              <input type="password" value={loginForm.password} onChange={(e) => setLoginForm((s) => ({ ...s, password: e.target.value }))} />
            </label>
            <button onClick={login}>Login</button>
          </div>

          <div className="panel">
            <h2>Register</h2>
            <label>
              Username
              <input value={registerForm.login} onChange={(e) => setRegisterForm((s) => ({ ...s, login: e.target.value }))} />
            </label>
            <label>
              Email
              <input value={registerForm.email} onChange={(e) => setRegisterForm((s) => ({ ...s, email: e.target.value }))} />
            </label>
            <label>
              Password
              <input type="password" value={registerForm.password} onChange={(e) => setRegisterForm((s) => ({ ...s, password: e.target.value }))} />
            </label>
            <button onClick={register}>Register</button>
            {activationLink ? (
              <div className="activation">
                <a href={activationLink} target="_blank" rel="noreferrer">
                  Activation link
                </a>
                <button onClick={activate}>Activate</button>
              </div>
            ) : null}
          </div>
        </section>
      ) : (
        <>
          <section className="panel">
            <h2>Session</h2>
            <p>
              User: <strong>{me?.login}</strong> ({me?.role})
            </p>
            <p>
              Login: <strong>{me?.login}</strong>
            </p>
            <button onClick={logout}>Logout</button>
          </section>

          <CrudPanel
            title="Animal Types"
            rows={animalTypes}
            fields={baseFields.animalTypes}
            readonlyColumns={[
              {
                name: "breeds_count",
                label: "Breeds Count",
                render: (row) => breeds.filter((b) => b.animal_type_id === row.id).length,
              },
            ]}
            onCreate={(d) => createRow(endpoints.animalTypes, d)}
            onUpdate={(id, d) => updateRow(endpoints.animalTypes, id, d)}
            onDelete={(id) => deleteRow(endpoints.animalTypes, id)}
          />

          <CrudPanel
            title="Breeds"
            rows={breeds}
            fields={baseFields.breeds}
            readonlyColumns={[
              {
                name: "animal_type_name",
                label: "Animal Type",
                render: (row) => animalTypeById.get(row.animal_type_id)?.name || "-",
              },
            ]}
            onCreate={(d) => createRow(endpoints.breeds, d)}
            onUpdate={(id, d) => updateRow(endpoints.breeds, id, d)}
            onDelete={(id) => deleteRow(endpoints.breeds, id)}
          />

          <CrudPanel
            title="Animals"
            rows={animals}
            fields={baseFields.animals}
            readonlyColumns={[
              {
                name: "breed_name",
                label: "Breed",
                render: (row) => breedById.get(row.breed_id)?.name || "-",
              },
              {
                name: "animal_type_name",
                label: "Animal Type",
                render: (row) => {
                  const breed = breedById.get(row.breed_id);
                  return breed ? animalTypeById.get(breed.animal_type_id)?.name || "-" : "-";
                },
              },
              {
                name: "parent_inventory",
                label: "Parent Inventory",
                render: (row) => (row.parent_id ? animalById.get(row.parent_id)?.inventory_number || "-" : "-"),
              },
            ]}
            onCreate={(d) => createRow(endpoints.animals, d)}
            onUpdate={(id, d) => updateRow(endpoints.animals, id, d)}
            onDelete={(id) => deleteRow(endpoints.animals, id)}
          />

          <CrudPanel
            title="Weightings"
            rows={weightings}
            fields={baseFields.weightings}
            readonlyColumns={[
              {
                name: "animal_inventory",
                label: "Animal Inventory",
                render: (row) => animalById.get(row.animal_id)?.inventory_number || "-",
              },
              {
                name: "animal_name",
                label: "Animal Name",
                render: (row) => animalById.get(row.animal_id)?.name || "-",
              },
              {
                name: "owner_login",
                label: "Owner Login",
                render: (row) => userById.get(row.owner_user_id)?.login || (isAdmin ? "-" : me?.login || "-"),
              },
            ]}
            onCreate={(d) => createRow(endpoints.weightings, d)}
            onUpdate={(id, d) => updateRow(endpoints.weightings, id, d)}
            onDelete={(id) => deleteRow(endpoints.weightings, id)}
          />

          {isAdmin ? (
            <section className="panel">
              <h2>Users (Admin only)</h2>
              <div className="form-row">
                <button onClick={seedMockData}>Fill Mock Data</button>
              </div>
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Active</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td>{u.id}</td>
                      <td>{u.login}</td>
                      <td>{u.email}</td>
                      <td>{u.role}</td>
                      <td>{String(u.is_active)}</td>
                      <td>
                        <button onClick={() => toggleUser(u)}>{u.is_active ? "Disable" : "Enable"}</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          ) : null}
        </>
      )}
    </div>
  );
}
