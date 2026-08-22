import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios"

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://192.168.227.129:8000/api/v1"

const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
})

// Injecte le token à chaque requête
apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token =
    localStorage.getItem("access_token") || localStorage.getItem("token") || localStorage.getItem("auth_token")
  
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  } else if (!token) {
    console.warn("[API] No token found in localStorage for request to", config.url)
  }
  
  return config
})

// Rafraîchit automatiquement le token si expiré (401)
let isRefreshing = false
let failedQueue: Array<{ resolve: (t: string) => void; reject: (e: unknown) => void }> = []

function processQueue(error: unknown, token: string | null = null) {
  failedQueue.forEach(({ resolve, reject }) => {
    if (token) resolve(token)
    else reject(error)
  })
  failedQueue = []
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    // Handle 403 Forbidden (no auth or no permission)
    if (error.response?.status === 403) {
      console.warn("[API] 403 Forbidden - redirecting to login", error.response?.data)
      localStorage.removeItem("access_token")
      localStorage.removeItem("token")
      localStorage.removeItem("refresh_token")
      localStorage.removeItem("user")
      window.location.href = "/login"
      return Promise.reject(error)
    }

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return apiClient(originalRequest)
        })
      }

      originalRequest._retry = true
      isRefreshing = true
      const refreshToken = localStorage.getItem("refresh_token")

      if (!refreshToken) {
        localStorage.removeItem("access_token")
        localStorage.removeItem("refresh_token")
        window.location.href = "/login"
        return Promise.reject(error)
      }

      try {
        const { data } = await axios.post(`${BASE_URL}/users/login/refresh/`, {
          refresh: refreshToken,
        })
        localStorage.setItem("access_token", data.access)
        processQueue(null, data.access)
        originalRequest.headers.Authorization = `Bearer ${data.access}`
        return apiClient(originalRequest)
      } catch (refreshError) {
        processQueue(refreshError, null)
        localStorage.removeItem("access_token")
        localStorage.removeItem("refresh_token")
        window.location.href = "/login"
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  },
)

export default apiClient