import { defineStore } from "pinia"
import { ref, computed } from "vue"
import { authApi } from "@/api/endpoints"
import type { User } from "@/types/models"

function getStoredValue(key: string) {
  if (typeof window === "undefined") return null
  return localStorage.getItem(key)
}

function findDeepValue(source: unknown, key: string): unknown {
  if (source == null || typeof source !== "object") return undefined

  if (key in source) {
    return (source as Record<string, unknown>)[key]
  }

  for (const value of Object.values(source as Record<string, unknown>)) {
    if (value && typeof value === "object") {
      const found = findDeepValue(value, key)
      if (found !== undefined) return found
    }
  }

  return undefined
}

function normalizeAuthPayload(payload: unknown) {
  const accessToken =
    (findDeepValue(payload, "access") as string | undefined) ??
    (findDeepValue(payload, "access_token") as string | undefined) ??
    (findDeepValue(payload, "token") as string | undefined) ??
    (findDeepValue(payload, "accessToken") as string | undefined) ??
    null

  const refreshToken =
    (findDeepValue(payload, "refresh") as string | undefined) ??
    (findDeepValue(payload, "refresh_token") as string | undefined) ??
    (findDeepValue(payload, "refreshToken") as string | undefined) ??
    null

  const user =
    (findDeepValue(payload, "user") as User | null | undefined) ??
    (findDeepValue(payload, "profile") as User | null | undefined) ??
    null

  return { accessToken, refreshToken, user }
}

export const useAuthStore = defineStore("auth", () => {
  const storedUser = typeof window === "undefined" ? null : JSON.parse(localStorage.getItem("user") || "null")
  const user = ref<User | null>(storedUser)
  const accessToken = ref<string | null>(getStoredValue("access_token") || getStoredValue("token"))

  const isAuthenticated = computed(() => !!accessToken.value)
  const role = computed(() => user.value?.role ?? null)

  async function login(email: string, password: string) {
    const response = await authApi.login(email, password)
    const data = response.data
    console.log('[Auth] Login data:', data)
    
    const normalized = normalizeAuthPayload(data)
    console.log('[Auth] Normalized:', normalized)

    if (normalized.accessToken) {
      accessToken.value = normalized.accessToken
      localStorage.setItem("access_token", normalized.accessToken)
      localStorage.setItem("token", normalized.accessToken)
      console.log("[Auth] Token stored successfully:", normalized.accessToken.substring(0, 20) + "...")
    } else {
      console.error('[Auth] No access token found!')
      console.log('[Auth] Data:', JSON.stringify(data, null, 2))
    }

    if (normalized.refreshToken) {
      localStorage.setItem("refresh_token", normalized.refreshToken)
      localStorage.setItem("refreshToken", normalized.refreshToken)
    }

    if (normalized.user) {
      user.value = normalized.user as User
      localStorage.setItem("user", JSON.stringify(normalized.user))
    }
  }

  async function logout() {
    const refresh = localStorage.getItem("refresh_token") || localStorage.getItem("refreshToken")
    try {
      if (refresh) await authApi.logout(refresh)
    } catch {
      // on déconnecte localement même si l'appel serveur échoue
    }
    user.value = null
    accessToken.value = null
    localStorage.removeItem("access_token")
    localStorage.removeItem("token")
    localStorage.removeItem("refresh_token")
    localStorage.removeItem("refreshToken")
    localStorage.removeItem("user")
  }

  async function fetchMe() {
    const { data } = await authApi.me()
    const meUser = (findDeepValue(data, "user") as User | null | undefined) ??
      (findDeepValue(data, "profile") as User | null | undefined) ??
      null

    if (meUser) {
      user.value = meUser as User
      localStorage.setItem("user", JSON.stringify(meUser))
    }
  }

  return { user, accessToken, isAuthenticated, role, login, logout, fetchMe }
})
