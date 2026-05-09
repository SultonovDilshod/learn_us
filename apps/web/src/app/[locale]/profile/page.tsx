"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";

interface Profile {
  first_name: string;
  last_name: string;
  xp_total: number;
  level: number;
  streak_days: number;
  country: string;
  region: string;
}

export default function ProfilePage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  useEffect(() => {
    api<Profile>("/auth/profile").then(setProfile).catch(() => {});
  }, []);
  if (!profile) return <p>...</p>;
  return (
    <div className="card mx-auto max-w-md space-y-2">
      <h1 className="font-display text-2xl font-bold">
        {profile.first_name} {profile.last_name}
      </h1>
      <p>Level: {profile.level}</p>
      <p>XP: {profile.xp_total}</p>
      <p>Streak: {profile.streak_days}🔥</p>
      <p>{profile.region}, {profile.country}</p>
    </div>
  );
}
