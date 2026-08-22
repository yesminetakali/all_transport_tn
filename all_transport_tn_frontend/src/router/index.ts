import { createRouter, createWebHistory } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: "/login", name: "login", component: () => import("@/views/LoginView.vue") },
    { path: "/register", name: "register", component: () => import("@/views/RegisterView.vue") },
    {
      path: "/",
      name: "trajets",
      component: () => import("@/views/TrajetsView.vue"),
      meta: { requiresAuth: true, roles: ["passenger"] },
    },
    {
      path: "/trajets/:id",
      name: "trajet-detail",
      component: () => import("@/views/TrajetDetailView.vue"),
      meta: { requiresAuth: true, roles: ["passenger"] },
    },
    {
      path: "/reservations",
      name: "reservations",
      component: () => import("@/views/ReservationsView.vue"),
      meta: { requiresAuth: true, roles: ["passenger"] },
    },
    {
      path: "/operator",
      name: "operator-dashboard",
      component: () => import("@/views/OperatorDashboardView.vue"),
      meta: { requiresAuth: true, roles: ["operator", "admin"] },
    },
    {
      path: "/driver",
      name: "driver-dashboard",
      component: () => import("@/views/DriverDashboardView.vue"),
      meta: { requiresAuth: true, roles: ["driver"] },
    },
    {
      path: "/admin",
      name: "admin-dashboard",
      component: () => import("@/views/AdminDashboardView.vue"),
      meta: { requiresAuth: true, roles: ["admin"] },
    },
    {
      path: "/notifications",
      name: "notifications",
      component: () => import("@/views/NotificationsView.vue"),
      meta: { requiresAuth: true },
    },
    {
      path: "/profile",
      name: "profile",
      component: () => import("@/views/ProfileView.vue"),
      meta: { requiresAuth: true },
    },
  ],
})

function homeRouteForRole(role: string | null) {
  if (role === "operator") return { name: "operator-dashboard" }
  if (role === "driver") return { name: "driver-dashboard" }
  if (role === "admin") return { name: "admin-dashboard" }
  return { name: "trajets" }
}

router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.name === "login" || to.name === "register") {
    return true
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "login" }
  }

  const allowedRoles = to.meta.roles as string[] | undefined
  if (allowedRoles && auth.role && !allowedRoles.includes(auth.role)) {
    return homeRouteForRole(auth.role)
  }

  return true
})

export default router