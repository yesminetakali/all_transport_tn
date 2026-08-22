<script setup lang="ts">
import { ref, onMounted } from "vue"
import { useRouter } from "vue-router"
import { trajetsApi } from "@/api/endpoints"
import type { Trajet } from "@/types/models"

const router = useRouter()
const trajets = ref<Trajet[]>([])
const loading = ref(true)
const errorMessage = ref("")

function getIsComplet(trajet: Trajet): boolean {
  return trajet.is_complet !== undefined ? trajet.is_complet : trajet.places_disponibles === 0
}

async function loadTrajets() {
  loading.value = true
  errorMessage.value = ""
  try {
    const { data } = await trajetsApi.list()
    trajets.value = Array.isArray(data.data) ? data.data : data.data ? [data.data] : []
  } catch (err: any) {
    errorMessage.value = err.response?.data?.error?.message || err.message || "Erreur lors du chargement des trajets."
    trajets.value = []
  } finally {
    loading.value = false
  }
}

function goToReservation(trajetId: string) {
  router.push(`/trajets/${trajetId}`)
}

onMounted(loadTrajets)

function formatDate(iso: string) {
  return new Date(iso).toLocaleString("fr-TN", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })
}
</script>

<template>
  <div class="mb-6">
    <h1 class="text-h4 font-weight-bold">Trajets disponibles</h1>
    <p class="text-medium-emphasis">Recherchez et réservez votre prochain trajet</p>
  </div>

  <v-row v-if="loading">
    <v-col v-for="n in 3" :key="n" cols="12" md="6" lg="4">
      <v-skeleton-loader type="card" rounded="xl" />
    </v-col>
  </v-row>

  <v-alert v-else-if="errorMessage" type="error" variant="tonal" rounded="lg">{{ errorMessage }}</v-alert>

  <v-row v-else>
    <v-col v-for="trajet in trajets" :key="trajet.id" cols="12" md="6" lg="4">
      <v-card class="soft-card h-100 d-flex flex-column" rounded="xl">
        <v-card-item>
          <div class="d-flex align-center ga-2 mb-2">
            <v-icon icon="mdi-map-marker" color="primary" size="20" />
            <span class="text-subtitle-1 font-weight-bold">{{ trajet.depart_lieu }} → {{ trajet.arrivee_lieu }}</span>
          </div>
          <div class="d-flex align-center ga-4 text-body-2 text-medium-emphasis">
            <span><v-icon icon="mdi-clock-outline" size="16" /> {{ formatDate(trajet.depart_datetime) }}</span>
            <span><v-icon icon="mdi-cash" size="16" /> {{ trajet.cout }} TND</span>
          </div>
        </v-card-item>

        <v-card-text class="flex-grow-1">
          <v-chip
            :color="getIsComplet(trajet) ? 'error' : 'success'"
            variant="tonal"
            size="small"
            rounded="lg"
          >
            {{ getIsComplet(trajet) ? "Complet" : `${trajet.places_disponibles} places disponibles` }}
          </v-chip>
        </v-card-text>

        <v-card-actions class="pa-4 pt-0">
          <v-btn
            block
            class="gradient-secondary"
            :disabled="getIsComplet(trajet)"
            @click="goToReservation(trajet.id)"
          >
            {{ getIsComplet(trajet) ? "Complet" : "Réserver" }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>

    <v-col v-if="!trajets.length" cols="12">
      <v-alert type="info" variant="tonal" rounded="lg">Aucun trajet disponible pour le moment.</v-alert>
    </v-col>
  </v-row>
</template>