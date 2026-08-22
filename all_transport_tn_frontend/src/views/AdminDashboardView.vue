<script setup lang="ts">
import { ref, onMounted } from "vue"
import { transportApi, trajetsApi, reservationsApi, driversApi, operatorsApi } from "@/api/endpoints"
import { Line, Doughnut, Bar } from "vue-chartjs"
import type { MoyenTransport, Trajet, Reservation, DriverProfile, OperatorProfile } from "@/types/models"

const vehicules = ref<MoyenTransport[]>([])
const trajets = ref<Trajet[]>([])
const reservations = ref<Reservation[]>([])
const drivers = ref<DriverProfile[]>([])
const operators = ref<OperatorProfile[]>([])
const loading = ref(true)
const activeTab = ref("apercu")

const statutColor: Record<string, string> = {
  en_service: "success", hors_service: "error", maintenance: "warning",
  pending: "warning", confirmed: "success", completed: "primary", cancelled: "error", refunded: "secondary",
  scheduled: "info", ongoing: "warning", delayed: "error",
}

const chartOptions = { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" as const } } }

const reservationsDansLeTemps = ref<any>({ labels: [], datasets: [] })
const vehiculesParType = ref<any>({ labels: [], datasets: [] })
const rolesUtilisateurs = ref<any>({ labels: [], datasets: [] })
const trajetsParStatut = ref<any>({ labels: [], datasets: [] })

function buildCharts() {
  const parJour: Record<string, number> = {}
  reservations.value.forEach((r) => {
    const jour = new Date(r.created_at).toLocaleDateString("fr-TN", { day: "2-digit", month: "short" })
    parJour[jour] = (parJour[jour] || 0) + 1
  })
  reservationsDansLeTemps.value = {
    labels: Object.keys(parJour),
    datasets: [{ label: "Réservations", data: Object.values(parJour), borderColor: "#16a34a", backgroundColor: "rgba(22,163,74,0.15)", tension: 0.3, fill: true }],
  }

  const typeCounts: Record<string, number> = {}
  vehicules.value.forEach((v) => { typeCounts[v.type] = (typeCounts[v.type] || 0) + 1 })
  vehiculesParType.value = {
    labels: Object.keys(typeCounts),
    datasets: [{ data: Object.values(typeCounts), backgroundColor: ["#16a34a", "#2563eb", "#f59e0b", "#8b5cf6"] }],
  }

  rolesUtilisateurs.value = {
    labels: ["Opérateurs", "Chauffeurs"],
    datasets: [{ data: [operators.value.length, drivers.value.length], backgroundColor: ["#2563eb", "#f59e0b"] }],
  }

  const etatCounts: Record<string, number> = {}
  trajets.value.forEach((t) => { etatCounts[t.etat] = (etatCounts[t.etat] || 0) + 1 })
  trajetsParStatut.value = {
    labels: Object.keys(etatCounts),
    datasets: [{ label: "Trajets", data: Object.values(etatCounts), backgroundColor: "#8b5cf6" }],
  }
}

async function loadData() {
  loading.value = true
  const [vRes, tRes, rRes, dRes, oRes] = await Promise.all([
    transportApi.list(),
    trajetsApi.list(),
    reservationsApi.list(),
    driversApi.list(),
    operatorsApi.list(),
  ])
  vehicules.value = vRes.data.data
  trajets.value = tRes.data.data
  reservations.value = rRes.data.data
  drivers.value = dRes.data.data
  operators.value = oRes.data.data
  loading.value = false
}

onMounted(async () => {
  await loadData()
  buildCharts()
})
</script>

<template>
  <h1 class="text-h4 font-weight-bold mb-2">Administration</h1>
  <p class="text-medium-emphasis mb-6">Vue globale de la plateforme</p>

  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <template v-else>
    <!-- KPI cards -->
    <v-row class="mb-6">
      <v-col cols="6" sm="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-text class="text-center pa-4">
            <v-icon icon="mdi-domain" color="accent" size="28" class="mb-2" />
            <div class="text-h5 font-weight-bold">{{ operators.length }}</div>
            <div class="text-caption text-medium-emphasis">Opérateurs</div>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="6" sm="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-text class="text-center pa-4">
            <v-icon icon="mdi-bus-multiple" color="secondary" size="28" class="mb-2" />
            <div class="text-h5 font-weight-bold">{{ vehicules.length }}</div>
            <div class="text-caption text-medium-emphasis">Véhicules</div>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="6" sm="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-text class="text-center pa-4">
            <v-icon icon="mdi-map-marker-path" color="primary" size="28" class="mb-2" />
            <div class="text-h5 font-weight-bold">{{ trajets.length }}</div>
            <div class="text-caption text-medium-emphasis">Trajets</div>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="6" sm="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-text class="text-center pa-4">
            <v-icon icon="mdi-ticket-confirmation" color="warning" size="28" class="mb-2" />
            <div class="text-h5 font-weight-bold">{{ reservations.length }}</div>
            <div class="text-caption text-medium-emphasis">Réservations</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Graphiques -->
    <v-row class="mb-6">
      <v-col cols="12" md="6">
        <v-card class="soft-card" rounded="xl">
          <v-card-item><v-card-title class="text-subtitle-1 font-weight-bold">Réservations dans le temps</v-card-title></v-card-item>
          <v-card-text style="height: 240px"><Line :data="reservationsDansLeTemps" :options="chartOptions" /></v-card-text>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-item><v-card-title class="text-subtitle-1 font-weight-bold">Véhicules</v-card-title></v-card-item>
          <v-card-text style="height: 240px"><Doughnut :data="vehiculesParType" :options="chartOptions" /></v-card-text>
        </v-card>
      </v-col>
      <v-col cols="6" md="3">
        <v-card class="soft-card" rounded="xl">
          <v-card-item><v-card-title class="text-subtitle-1 font-weight-bold">Utilisateurs</v-card-title></v-card-item>
          <v-card-text style="height: 240px"><Doughnut :data="rolesUtilisateurs" :options="chartOptions" /></v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12">
        <v-card class="soft-card" rounded="xl">
          <v-card-item><v-card-title class="text-subtitle-1 font-weight-bold">Trajets par statut</v-card-title></v-card-item>
          <v-card-text style="height: 200px"><Bar :data="trajetsParStatut" :options="chartOptions" /></v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-tabs v-model="activeTab" class="mb-6" color="primary">
      <v-tab value="apercu">Aperçu</v-tab>
      <v-tab value="operateurs">Opérateurs ({{ operators.length }})</v-tab>
      <v-tab value="vehicules">Véhicules ({{ vehicules.length }})</v-tab>
      <v-tab value="chauffeurs">Chauffeurs ({{ drivers.length }})</v-tab>
      <v-tab value="trajets">Trajets ({{ trajets.length }})</v-tab>
      <v-tab value="reservations">Réservations ({{ reservations.length }})</v-tab>
    </v-tabs>

    <v-window v-model="activeTab">
      <!-- APERÇU -->
      <v-window-item value="apercu">
        <v-row>
          <v-col cols="12" md="6">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">Derniers trajets</v-card-title>
              </v-card-item>
              <v-list density="compact">
                <v-list-item v-for="t in trajets.slice(0, 5)" :key="t.id">
                  <template #prepend>
                    <v-chip :color="statutColor[t.etat] || 'default'" size="x-small" variant="tonal" class="mr-2">
                      {{ t.etat }}
                    </v-chip>
                  </template>
                  {{ t.depart_lieu }} → {{ t.arrivee_lieu }}
                </v-list-item>
              </v-list>
            </v-card>
          </v-col>
          <v-col cols="12" md="6">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">Dernières réservations</v-card-title>
              </v-card-item>
              <v-list density="compact">
                <v-list-item v-for="r in reservations.slice(0, 5)" :key="r.id">
                  <template #prepend>
                    <v-chip :color="statutColor[r.statut] || 'default'" size="x-small" variant="tonal" class="mr-2">
                      {{ r.statut }}
                    </v-chip>
                  </template>
                  {{ r.trajet_detail?.depart_lieu }} → {{ r.trajet_detail?.arrivee_lieu }}
                  ({{ r.nombre_places }} place(s))
                </v-list-item>
              </v-list>
            </v-card>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- OPÉRATEURS -->
      <v-window-item value="operateurs">
        <v-row>
          <v-col v-for="op in operators" :key="op.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">{{ op.organisation_name }}</v-card-title>
                <v-card-subtitle>{{ op.organisation_type }}</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <div class="text-body-2 text-medium-emphasis">{{ op.user.email }}</div>
                <v-chip :color="op.is_verified_operator ? 'success' : 'warning'" size="small" variant="tonal" class="mt-2">
                  {{ op.is_verified_operator ? "Vérifié" : "Non vérifié" }}
                </v-chip>
              </v-card-text>
            </v-card>
          </v-col>
          <v-col v-if="!operators.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucun opérateur enregistré.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- VÉHICULES -->
      <v-window-item value="vehicules">
        <v-row>
          <v-col v-for="v in vehicules" :key="v.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">{{ v.type }} — {{ v.immatriculation }}</v-card-title>
                <v-card-subtitle>{{ v.marque }} {{ v.modele }} — {{ v.capacite }} places</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <v-chip :color="statutColor[v.statut] || 'default'" size="small" variant="tonal" class="mb-2">{{ v.statut }}</v-chip>
                <div class="text-body-2 text-medium-emphasis">Opérateur : {{ v.operator_detail?.organisation_name || "—" }}</div>
              </v-card-text>
            </v-card>
          </v-col>
          <v-col v-if="!vehicules.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucun véhicule enregistré.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- CHAUFFEURS -->
      <v-window-item value="chauffeurs">
        <v-row>
          <v-col v-for="d in drivers" :key="d.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">
                  {{ d.user.first_name }} {{ d.user.last_name }}
                </v-card-title>
                <v-card-subtitle>{{ d.user.email }}</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <div class="text-body-2 text-medium-emphasis">Permis : {{ d.license_number }}</div>
                <div class="text-body-2 text-medium-emphasis">{{ d.years_of_experience }} an(s) d'expérience</div>
                <v-chip :color="d.is_available ? 'success' : 'default'" size="small" variant="tonal" class="mt-2">
                  {{ d.is_available ? "Disponible" : "Indisponible" }}
                </v-chip>
              </v-card-text>
            </v-card>
          </v-col>
          <v-col v-if="!drivers.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucun chauffeur enregistré.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- TRAJETS -->
      <v-window-item value="trajets">
        <v-row>
          <v-col v-for="t in trajets" :key="t.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">{{ t.depart_lieu }} → {{ t.arrivee_lieu }}</v-card-title>
                <v-card-subtitle>{{ new Date(t.depart_datetime).toLocaleString("fr-TN") }}</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <v-chip :color="statutColor[t.etat] || 'default'" size="small" variant="tonal" class="mb-2">{{ t.etat }}</v-chip>
                <div class="text-body-2 text-medium-emphasis">{{ t.places_disponibles }} places dispo — {{ t.cout }} TND</div>
              </v-card-text>
            </v-card>
          </v-col>
          <v-col v-if="!trajets.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucun trajet créé.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- RÉSERVATIONS -->
      <v-window-item value="reservations">
        <v-row>
          <v-col v-for="r in reservations" :key="r.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title v-if="r.trajet_detail" class="text-subtitle-1 font-weight-bold">
                  {{ r.trajet_detail.depart_lieu }} → {{ r.trajet_detail.arrivee_lieu }}
                </v-card-title>
              </v-card-item>
              <v-card-text>
                <div class="text-body-2 mb-2">{{ r.nombre_places }} place(s)</div>
                <v-chip :color="statutColor[r.statut] || 'default'" size="small" variant="tonal">{{ r.statut }}</v-chip>
                <div v-if="r.paiement" class="text-body-2 text-medium-emphasis mt-2">Paiement : {{ r.paiement.statut }}</div>
              </v-card-text>
            </v-card>
          </v-col>
          <v-col v-if="!reservations.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucune réservation pour l'instant.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>
    </v-window>
  </template>
</template>