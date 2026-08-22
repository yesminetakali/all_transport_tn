<script setup lang="ts">
import { ref, onMounted } from "vue"
import { useAuthStore } from "@/stores/auth"
import { authApi } from "@/api/endpoints"
import type { Subscription } from "@/types/models"

const auth = useAuthStore()
const subscriptions = ref<Subscription[]>([])
const loading = ref(true)
const purchasing = ref(false)
const purchaseMessage = ref("")
const selectedPlan = ref("mensuel")

const plans = [
  { value: "mensuel", label: "Mensuel", prix: "60 TND", duree: "30 jours", icon: "mdi-calendar-month" },
  { value: "trimestriel", label: "Trimestriel", prix: "150 TND", duree: "90 jours", icon: "mdi-calendar-range" },
  { value: "annuel", label: "Annuel", prix: "350 TND", duree: "365 jours", icon: "mdi-calendar-star" },
  { value: "etudiant", label: "Étudiant", prix: "30 TND", duree: "30 jours", icon: "mdi-school" },
]

async function loadSubscriptions() {
  if (auth.role !== "passenger") {
    loading.value = false
    return
  }
  loading.value = true
  const { data } = await authApi.mySubscriptions()
  subscriptions.value = data.data
  loading.value = false
}

async function acheterAbonnement() {
  purchasing.value = true
  purchaseMessage.value = ""
  try {
    await authApi.acheterAbonnement(selectedPlan.value)
    purchaseMessage.value = "✔ Abonnement souscrit avec succès !"
    await loadSubscriptions()
  } catch (err: any) {
    purchaseMessage.value = err.response?.data?.error?.message || "Erreur lors de l'achat."
  } finally {
    purchasing.value = false
  }
}

onMounted(loadSubscriptions)
</script>

<template>
  <h1 class="text-h4 font-weight-bold mb-6">Mon profil</h1>

  <v-row>
    <v-col cols="12" :md="auth.role === 'passenger' ? 4 : 12">
      <v-card class="soft-card" rounded="xl">
        <v-card-text class="text-center pa-6">
          <v-avatar color="accent" size="80" class="mb-3">
            <span class="text-h5 text-white font-weight-bold">
              {{ auth.user?.first_name?.[0] }}{{ auth.user?.last_name?.[0] }}
            </span>
          </v-avatar>
          <div class="text-h6 font-weight-bold">{{ auth.user?.first_name }} {{ auth.user?.last_name }}</div>
          <v-chip color="primary" variant="tonal" size="small" class="mt-2">{{ auth.user?.role }}</v-chip>

          <v-divider class="my-4" />

          <div class="text-left">
            <div class="d-flex align-center ga-2 mb-2 text-body-2">
              <v-icon icon="mdi-email-outline" size="18" color="medium-emphasis" />
              {{ auth.user?.email }}
            </div>
            <div class="d-flex align-center ga-2 mb-2 text-body-2">
              <v-icon icon="mdi-phone-outline" size="18" color="medium-emphasis" />
              {{ auth.user?.phone }}
            </div>
            <div class="d-flex align-center ga-2 text-body-2">
              <v-icon icon="mdi-card-account-details-outline" size="18" color="medium-emphasis" />
              {{ auth.user?.cin }}
            </div>
          </div>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col v-if="auth.role === 'passenger'" cols="12" md="8">
      <v-card class="soft-card mb-4" rounded="xl">
        <v-card-item>
          <v-card-title class="text-subtitle-1 font-weight-bold">Mes abonnements</v-card-title>
        </v-card-item>
        <v-card-text>
          <div v-if="loading" class="d-flex justify-center py-4">
            <v-progress-circular indeterminate color="primary" />
          </div>
          <template v-else>
            <v-alert
              v-for="sub in subscriptions"
              :key="sub.id"
              :type="sub.is_valid ? 'success' : 'info'"
              variant="tonal"
              rounded="lg"
              class="mb-2"
            >
              <div class="d-flex justify-space-between align-center">
                <span>{{ sub.type }} — {{ sub.date_debut }} → {{ sub.date_fin }} ({{ sub.montant }} TND)</span>
                <v-chip v-if="sub.is_valid" color="success" size="x-small">Actif</v-chip>
              </div>
            </v-alert>
            <p v-if="!subscriptions.length" class="text-medium-emphasis">Aucun abonnement pour le moment.</p>
          </template>
        </v-card-text>
      </v-card>

      <v-card class="soft-card" rounded="xl">
        <v-card-item>
          <v-card-title class="text-subtitle-1 font-weight-bold">Souscrire à un abonnement</v-card-title>
        </v-card-item>
        <v-card-text>
          <v-row dense>
            <v-col v-for="plan in plans" :key="plan.value" cols="6" sm="3">
              <v-card
                :class="['plan-card', 'soft-card', { 'plan-selected': selectedPlan === plan.value }]"
                rounded="lg"
                @click="selectedPlan = plan.value"
              >
                <v-card-text class="text-center pa-3">
                  <v-icon :icon="plan.icon" :color="selectedPlan === plan.value ? 'primary' : 'medium-emphasis'" size="24" class="mb-1" />
                  <div class="text-body-2 font-weight-bold">{{ plan.label }}</div>
                  <div class="text-caption">{{ plan.prix }}</div>
                  <div class="text-caption text-medium-emphasis">{{ plan.duree }}</div>
                </v-card-text>
              </v-card>
            </v-col>
          </v-row>

          <v-alert
            v-if="purchaseMessage"
            :type="purchaseMessage.startsWith('✔') ? 'success' : 'error'"
            variant="tonal"
            rounded="lg"
            class="mt-4"
          >
            {{ purchaseMessage }}
          </v-alert>

          <v-btn class="gradient-primary mt-4" block :loading="purchasing" @click="acheterAbonnement">
            Souscrire (paiement simulé)
          </v-btn>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<style scoped>
.plan-card {
  cursor: pointer;
  border: 2px solid transparent !important;
  transition: border-color 0.2s ease;
}
.plan-selected {
  border-color: rgb(var(--v-theme-primary)) !important;
}
</style>