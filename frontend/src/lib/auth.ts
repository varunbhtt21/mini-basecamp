import { api } from "./api";
import { AuthResponse, User } from "@/types";

export const authService = {
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const { data } = await api.post<AuthResponse>("/auth/login", { email, password });
    localStorage.setItem("token", data.access_token);
    return data;
  },

  register: async (email: string, password: string, full_name: string): Promise<AuthResponse> => {
    const { data } = await api.post<AuthResponse>("/auth/register", {
      email,
      password,
      full_name,
    });
    localStorage.setItem("token", data.access_token);
    return data;
  },

  logout: async (): Promise<void> => {
    await api.post("/auth/logout");
    localStorage.removeItem("token");
  },

  getCurrentUser: async (): Promise<User> => {
    const { data } = await api.get<User>("/auth/me");
    return data;
  },

  updateProfile: async (updates: Partial<User>): Promise<User> => {
    const { data } = await api.patch<User>("/users/me", updates);
    return data;
  },
};
