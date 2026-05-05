import axios from "axios";
import router from "@/router";
import storage from "@/utils/storage";

const http = axios.create({
  timeout: 30000,
  withCredentials: true,
  baseURL: "/springbooton398",
  headers: {
    "Content-Type": "application/json; charset=utf-8",
  },
});

http.interceptors.request.use(
  (config) => {
    const token = storage.get("Token");
    if (token) {
      config.headers.Token = token;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

http.interceptors.response.use(
  (response) => {
    if (response.data?.code === 401) {
      const currentPath = router.currentRoute.value?.fullPath || "/discover";
      router.push({ name: "login", query: { redirect: currentPath } });
    }
    return response;
  },
  (error) => Promise.reject(error)
);

export default http;
