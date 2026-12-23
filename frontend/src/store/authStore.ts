import { create } from "zustand";
import { api } from "@/services/api";
import type { User } from "@/types";

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  hasPermission: (code: string) => boolean;
}

const storedUserRaw = localStorage.getItem("tiq_user");
const initialUser: User | null = storedUserRaw ? JSON.parse(storedUserRaw) : null;
const initialToken = localStorage.getItem("tiq_access_token");

export const useAuthStore = create<AuthState>((set, get) => ({
  user: initialUser,
  accessToken: initialToken,
  isAuthenticated: Boolean(initialToken && initialUser),
  isLoading: false,

  login: async (email: string, password: string) => {
    set({ isLoading: true });
    try {
      const res = await api.post("/auth/login/", { email, password });
      const { access, refresh, user } = res.data;
      localStorage.setItem("tiq_access_token", access);
      localStorage.setItem("tiq_refresh_token", refresh);
      localStorage.setItem("tiq_user", JSON.stringify(user));
      set({ user, accessToken: access, isAuthenticated: true, isLoading: false });
    } catch (err) {
      set({ isLoading: false });
      throw err;
    }
  },

  logout: async () => {
    const refresh = localStorage.getItem("tiq_refresh_token");
    try {
      if (refresh) {
        await api.post("/auth/logout/", { refresh });
      }
    } catch {
      // ignore network error on logout
    } finally {
      localStorage.removeItem("tiq_access_token");
      localStorage.removeItem("tiq_refresh_token");
      localStorage.removeItem("tiq_user");
      set({ user: null, accessToken: null, isAuthenticated: false });
    }
  },

  refreshProfile: async () => {
    try {
      const res = await api.get("/auth/profile/");
      localStorage.setItem("tiq_user", JSON.stringify(res.data));
      set({ user: res.data, isAuthenticated: true });
    } catch {
      localStorage.removeItem("tiq_access_token");
      localStorage.removeItem("tiq_refresh_token");
      localStorage.removeItem("tiq_user");
      set({ user: null, accessToken: null, isAuthenticated: false });
    }
  },

  hasPermission: (code: string) => {
    const u = get().user;
    if (!u) return false;
    if (u.is_superuser) return true;
    return u.permissions.includes(code);
  },
}));
