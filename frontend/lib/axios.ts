import axios from "axios";

const getApiBaseUrl = () => {
  if (typeof window !== "undefined") {
    const { hostname } = window.location;
    const isLocalFrontend = hostname === "localhost" || hostname === "127.0.0.1";
    const backendHost = isLocalFrontend ? "127.0.0.1" : hostname;

    return `http://${backendHost}:8000`;
  }

  return process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
};

const api = axios.create({
  timeout: 8000,
});

api.interceptors.request.use((config) => {
  config.baseURL = getApiBaseUrl();
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("token");
    if (token && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Automatically handle expired tokens or missing credentials
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401 && typeof window !== "undefined") {
      const isAuthPage = window.location.pathname.startsWith("/auth");
      if (!isAuthPage) {
        localStorage.removeItem("token");
        localStorage.removeItem("sessionId");
        window.location.href = "/auth/login";
      }
    }
    return Promise.reject(error);
  }
);

export default api;
