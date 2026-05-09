"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";

interface User {
  id: string;
  email: string;
  role: string;
  is_active: boolean;
  date_joined: string;
}
interface List { results: User[] }

const ROLES = ["super_admin", "admin", "moderator", "user"];

export default function AdminUsers() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const res = await api<List>("/users/");
      setUsers(res.results || []);
    } finally {
      setLoading(false);
    }
  }
  useEffect(() => {
    load();
  }, []);

  async function setRole(id: string, role: string) {
    await api(`/users/${id}/set_role/`, { body: { role } });
    load();
  }
  async function deactivate(id: string) {
    await api(`/users/${id}/deactivate/`, { body: {} });
    load();
  }

  if (loading) return <p>...</p>;
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-slate-500">
            <th className="py-1">Email</th>
            <th>Role</th>
            <th>Active</th>
            <th>Joined</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id} className="border-t border-slate-100 dark:border-slate-800">
              <td className="py-2">{u.email}</td>
              <td>
                <select
                  className="input py-1 text-xs"
                  value={u.role}
                  onChange={(e) => setRole(u.id, e.target.value)}
                >
                  {ROLES.map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </td>
              <td>{u.is_active ? "✓" : "—"}</td>
              <td className="text-slate-500">{new Date(u.date_joined).toLocaleDateString()}</td>
              <td>
                {u.is_active && (
                  <button className="text-xs text-red-600" onClick={() => deactivate(u.id)}>
                    Bloklash
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
