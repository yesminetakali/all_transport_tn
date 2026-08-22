<script setup lang="ts">
import { computed, ref } from "vue"
import { RouterView, useRouter, useRoute } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const drawer = ref(true)

async function handleLogout() {
  await auth.logout()
  router.push({ name: "login" })
}
const navItems = computed(() => {
  const items = []
  if (auth.role === "passenger") {
    items.push({ title: "Trajets", icon: "mdi-map-marker-path", to: "/" })
    items.push({ title: "Mes réservations", icon: "mdi-ticket-confirmation", to: "/reservations" })
  }
  if (auth.role === "operator") {
    items.push({ title: "Tableau de bord", icon: "mdi-view-dashboard", to: "/operator" })
  }
  if (auth.role === "driver") {
    items.push({ title: "Tableau de bord", icon: "mdi-steering", to: "/driver" })
  }
  if (auth.role === "admin") {
    items.push({ title: "Administration", icon: "mdi-shield-crown", to: "/admin" })
  }
  items.push({ title: "Notifications", icon: "mdi-bell", to: "/notifications" })
  items.push({ title: "Profil", icon: "mdi-account-circle", to: "/profile" })
  return items
})

const roleColor = computed(() => {
  const colors: Record<string, string> = {
    passenger: "primary",
    admin: "accent",
    operator: "secondary",
    driver: "warning",
  }
  return colors[auth.role || ""] || "primary"
})
</script>

<template>
  <v-app>
    <template v-if="auth.isAuthenticated">
      <v-navigation-drawer v-model="drawer" class="gradient-primary" theme="dark" width="260">
        <div class="pa-6">
          <div class="text-h6 font-weight-bold mb-1">all_transport_tn</div>
          <div class="text-caption text-white text-opacity-80">Transport public unifié</div>
        </div>

        <v-divider class="border-opacity-25" />

        <v-list class="pa-3" nav>
          <v-list-item
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            :prepend-icon="item.icon"
            :title="item.title"
            rounded="lg"
            class="mb-1"
            :active="route.path === item.to"
          />
        </v-list>
      </v-navigation-drawer>

      <v-app-bar flat color="surface" class="border-b">
        <v-app-bar-nav-icon @click="drawer = !drawer" />
        <v-spacer />
        <div class="d-flex align-center ga-3 mr-4">
          <div class="text-right">
            <div class="text-body-2 font-weight-medium">
              {{ auth.user?.first_name }} {{ auth.user?.last_name }}
            </div>
            <v-chip :color="roleColor" size="x-small" variant="flat">{{ auth.role }}</v-chip>
          </div>
          <v-avatar :color="roleColor" size="40">
            <span class="text-white font-weight-bold">
              {{ auth.user?.first_name?.[0] }}{{ auth.user?.last_name?.[0] }}
            </span>
          </v-avatar>
          <v-btn icon="mdi-logout" variant="text" color="error" @click="handleLogout" />
        </div>
      </v-app-bar>
    </template>

    <v-main :class="{ 'bg-background': auth.isAuthenticated }">
      <v-container fluid class="pa-6">
        <RouterView />
      </v-container>
    </v-main>
  </v-app>
</template>