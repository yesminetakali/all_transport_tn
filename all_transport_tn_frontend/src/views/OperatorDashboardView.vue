<script setup lang="ts">
import { ref, onMounted, computed } from "vue"
import { transportApi, trajetsApi, reservationsApi, driversApi } from "@/api/endpoints"
import { Line, Doughnut, Bar } from "vue-chartjs"
import type { MoyenTransport, Trajet, Reservation, DriverProfile } from "@/types/models"

const vehicules = ref<MoyenTransport[]>([])
const trajets = ref<Trajet[]>([])
const reservations = ref<Reservation[]>([])
const drivers = ref<DriverProfile[]>([])
const loading = ref(true)
const activeTab = ref("vehicules")

const showVehiculeForm = ref(false)
const newVehicule = ref({ type: "bus", capacite: 40, immatriculation: "", marque: "", modele: "" })

const showTrajetForm = ref(false)
const newTrajet = ref({
  depart_lieu: "", arrivee_lieu: "", depart_datetime: "", arrivee_datetime: "",
  distance: 0, cout: 0, moyen_transport: "",
})

const statutColor: Record<string, string> = {
  en_service: "success", hors_service: "error", maintenance: "warning",
  pending: "warning", confirmed: "success", completed: "primary", cancelled: "error", refunded: "secondary",
}

async function loadData() {
  loading.value = true
  const [vRes, tRes, rRes, dRes] = await Promise.all([
    transportApi.list(), trajetsApi.list(), reservationsApi.list(), driversApi.list(),
  ])
  vehicules.value = vRes.data.data
  trajets.value = tRes.data.data
  reservations.value = rRes.data.data
  drivers.value = dRes.data.data
  loading.value = false
}

async function creerVehicule() {
  await transportApi.create(newVehicule.value as any)
  showVehiculeForm.value = false
  newVehicule.value = { type: "bus", capacite: 40, immatriculation: "", marque: "", modele: "" }
  await loadData()
}

async function changerStatutVehicule(vehicule: MoyenTransport, statut: string) {
  await transportApi.update(vehicule.id, { statut } as any)
  await loadData()
}

async function affecterChauffeur(vehicule: MoyenTransport, chauffeurId: string) {
  await transportApi.update(vehicule.id, { chauffeur_actuel: chauffeurId || null } as any)
  await loadData()
}

async function supprimerVehicule(id: string) {
  if (!confirm("Supprimer ce véhicule ?")) return
  await transportApi.delete(id)
  await loadData()
}

async function creerTrajet() {
  await trajetsApi.create(newTrajet.value as any)
  showTrajetForm.value = false
  newTrajet.value = {
    depart_lieu: "", arrivee_lieu: "", depart_datetime: "", arrivee_datetime: "",
    distance: 0, cout: 0, moyen_transport: "",
  }
  await loadData()
}

function reservationsPourTrajet(trajetId: string) {
  return reservations.value.filter((r) => r.trajet === trajetId)
}

async function affecterChauffeurAuTrajet(trajet: Trajet, chauffeurId: string) {
  if (!trajet.moyen_transport) return
  await transportApi.update(trajet.moyen_transport, { chauffeur_actuel: chauffeurId || null } as any)
  await loadData()
}

function chauffeurDuTrajet(trajet: Trajet): string {
  const vehicule = vehicules.value.find((v) => v.id === trajet.moyen_transport)
  return vehicule?.chauffeur_actuel || ""
}

// ── Graphiques ───────────────────────────────────────────────────────
const chartOptions = { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" as const } } }

const reservationsDansLeTemps = computed(() => {
  const parJour: Record<string, number> = {}
  reservations.value.forEach((r) => {
    const jour = new Date(r.created_at).toLocaleDateString("fr-TN", { day: "2-digit", month: "short" })
    parJour[jour] = (parJour[jour] || 0) + 1
  })
  const labels = Object.keys(parJour)
  return {
    labels,
    datasets: [{ label: "Réservations", data: labels.map((l) => parJour[l]), borderColor: "#2563eb", backgroundColor: "rgba(37,99,235,0.15)", tension: 0.3, fill: true }],
  }
})

const vehiculesParType = computed(() => {
  const counts: Record<string, number> = {}
  vehicules.value.forEach((v) => { counts[v.type] = (counts[v.type] || 0) + 1 })
  return {
    labels: Object.keys(counts),
    datasets: [{ data: Object.values(counts), backgroundColor: ["#16a34a", "#2563eb", "#f59e0b", "#8b5cf6"] }],
  }
})

const trajetsParStatut = computed(() => {
  const counts: Record<string, number> = {}
  trajets.value.forEach((t) => { counts[t.etat] = (counts[t.etat] || 0) + 1 })
  return {
    labels: Object.keys(counts),
    datasets: [{ label: "Trajets", data: Object.values(counts), backgroundColor: "#8b5cf6" }],
  }
})

onMounted(loadData)
</script>

<template>
  <h1 class="text-h4 font-weight-bold mb-6">Tableau de bord — Opérateur</h1>

  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <template v-else>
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
          <v-card-item><v-card-title class="text-subtitle-1 font-weight-bold">Trajets</v-card-title></v-card-item>
          <v-card-text style="height: 240px"><Bar :data="trajetsParStatut" :options="chartOptions" /></v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-tabs v-model="activeTab" class="mb-6" color="primary">
      <v-tab value="vehicules">Véhicules ({{ vehicules.length }})</v-tab>
      <v-tab value="trajets">Trajets ({{ trajets.length }})</v-tab>
      <v-tab value="reservations">Réservations ({{ reservations.length }})</v-tab>
    </v-tabs>

    <v-window v-model="activeTab">
      <!-- VÉHICULES -->
      <v-window-item value="vehicules">
        <div class="d-flex justify-space-between align-center mb-4">
          <h2 class="text-h6 font-weight-bold">Mes véhicules</h2>
          <v-btn class="gradient-primary" rounded="lg" @click="showVehiculeForm = !showVehiculeForm">
            <v-icon start icon="mdi-plus" /> {{ showVehiculeForm ? "Annuler" : "Ajouter un véhicule" }}
          </v-btn>
        </div>

        <v-card v-if="showVehiculeForm" class="soft-card mb-5" rounded="xl">
          <v-card-text>
            <v-form @submit.prevent="creerVehicule">
              <v-row dense>
                <v-col cols="6" sm="3">
                  <v-select v-model="newVehicule.type" label="Type" :items="['bus', 'louage', 'train', 'taxi']" />
                </v-col>
                <v-col cols="6" sm="3"><v-text-field v-model.number="newVehicule.capacite" type="number" label="Capacité" /></v-col>
                <v-col cols="12" sm="3"><v-text-field v-model="newVehicule.immatriculation" label="Immatriculation" /></v-col>
                <v-col cols="6" sm="3"><v-text-field v-model="newVehicule.marque" label="Marque" /></v-col>
                <v-col cols="6" sm="3"><v-text-field v-model="newVehicule.modele" label="Modèle" /></v-col>
              </v-row>
              <v-btn type="submit" class="gradient-primary" rounded="lg">Créer</v-btn>
            </v-form>
          </v-card-text>
        </v-card>

        <v-row>
          <v-col v-for="v in vehicules" :key="v.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">{{ v.type }} — {{ v.immatriculation }}</v-card-title>
                <v-card-subtitle>{{ v.marque }} {{ v.modele }} — {{ v.capacite }} places</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <div class="text-body-2 text-medium-emphasis mb-3">
                  <v-icon icon="mdi-map-marker-outline" size="16" /> {{ v.ville_actuelle || "—" }}
                </div>
                <v-select
                  :model-value="v.statut"
                  label="Statut"
                  density="compact"
                  class="mb-2"
                  :items="[
                    { title: 'En service', value: 'en_service' },
                    { title: 'Hors service', value: 'hors_service' },
                    { title: 'En maintenance', value: 'maintenance' },
                  ]"
                  @update:model-value="(val: string) => changerStatutVehicule(v, val)"
                />
                <v-select
                  :model-value="v.chauffeur_actuel || ''"
                  label="Chauffeur affecté"
                  density="compact"
                  :items="[{ title: '— Aucun —', value: '' }, ...drivers.map(d => ({ title: `${d.user.first_name} ${d.user.last_name}`, value: d.id }))]"
                  @update:model-value="(val: string) => affecterChauffeur(v, val)"
                />
              </v-card-text>
              <v-card-actions>
                <v-btn variant="tonal" color="error" size="small" rounded="lg" @click="supprimerVehicule(v.id)">
                  <v-icon start icon="mdi-delete-outline" size="18" /> Supprimer
                </v-btn>
              </v-card-actions>
            </v-card>
          </v-col>
          <v-col v-if="!vehicules.length" cols="12">
            <v-alert type="info" variant="tonal" rounded="lg">Aucun véhicule enregistré.</v-alert>
          </v-col>
        </v-row>
      </v-window-item>

      <!-- TRAJETS -->
      <v-window-item value="trajets">
        <div class="d-flex justify-space-between align-center mb-4">
          <h2 class="text-h6 font-weight-bold">Mes trajets</h2>
          <v-btn class="gradient-primary" rounded="lg" @click="showTrajetForm = !showTrajetForm">
            <v-icon start icon="mdi-plus" /> {{ showTrajetForm ? "Annuler" : "Créer un trajet" }}
          </v-btn>
        </div>

        <v-card v-if="showTrajetForm" class="soft-card mb-5" rounded="xl">
          <v-card-text>
            <v-form @submit.prevent="creerTrajet">
              <v-row dense>
                <v-col cols="6"><v-text-field v-model="newTrajet.depart_lieu" label="Lieu de départ" /></v-col>
                <v-col cols="6"><v-text-field v-model="newTrajet.arrivee_lieu" label="Lieu d'arrivée" /></v-col>
                <v-col cols="6"><v-text-field v-model="newTrajet.depart_datetime" type="datetime-local" label="Départ" /></v-col>
                <v-col cols="6"><v-text-field v-model="newTrajet.arrivee_datetime" type="datetime-local" label="Arrivée" /></v-col>
                <v-col cols="6"><v-text-field v-model.number="newTrajet.distance" type="number" label="Distance (km)" /></v-col>
                <v-col cols="6"><v-text-field v-model.number="newTrajet.cout" type="number" label="Coût (TND)" /></v-col>
                <v-col cols="12">
                  <v-select
                    v-model="newTrajet.moyen_transport"
                    label="Véhicule"
                    :items="vehicules.map(v => ({ title: `${v.type} — ${v.immatriculation}`, value: v.id }))"
                  />
                </v-col>
              </v-row>
              <v-btn type="submit" class="gradient-primary" rounded="lg">Créer</v-btn>
            </v-form>
          </v-card-text>
        </v-card>

        <v-row>
          <v-col v-for="t in trajets" :key="t.id" cols="12" sm="6" lg="4">
            <v-card class="soft-card" rounded="xl">
              <v-card-item>
                <v-card-title class="text-subtitle-1 font-weight-bold">{{ t.depart_lieu }} → {{ t.arrivee_lieu }}</v-card-title>
                <v-card-subtitle>{{ new Date(t.depart_datetime).toLocaleString("fr-TN") }}</v-card-subtitle>
              </v-card-item>
              <v-card-text>
                <v-chip :color="statutColor[t.etat] || 'default'" size="small" variant="tonal" class="mb-2">{{ t.etat }}</v-chip>
                <div class="text-body-2 text-medium-emphasis mb-1">{{ t.places_disponibles }} places dispo — {{ t.cout }} TND</div>
                <div class="text-body-2 text-medium-emphasis mb-3">{{ reservationsPourTrajet(t.id).length }} réservation(s)</div>

                <v-select
                  :model-value="chauffeurDuTrajet(t)"
                  label="Chauffeur affecté"
                  density="compact"
                  :items="[{ title: '— Aucun —', value: '' }, ...drivers.map(d => ({ title: `${d.user.first_name} ${d.user.last_name}`, value: d.id }))]"
                  @update:model-value="(val: string) => affecterChauffeurAuTrajet(t, val)"
                />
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
        <h2 class="text-h6 font-weight-bold mb-4">Réservations sur mes trajets</h2>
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