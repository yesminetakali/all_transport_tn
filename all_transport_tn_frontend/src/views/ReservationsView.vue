<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from "vue"
import { reservationsApi, geolocalisationApi } from "@/api/endpoints"
import type { Reservation, PositionGPS } from "@/types/models"

const reservations = ref<Reservation[]>([])
const loading = ref(true)
const errorMessage = ref("")

const statutColor: Record<string, string> = {
  pending: "warning",
  confirmed: "success",
  completed: "primary",
  cancelled: "error",
  refunded: "secondary",
}

const emojiTransport: Record<string, string> = {
  bus: "🚌",
  louage: "🚐",
  train: "🚆",
  taxi: "🚕",
}

function getEmoji(type?: string) {
  return emojiTransport[type || ""] || "🚗"
}

// Peut-on suivre ce véhicule ? Réservation confirmée + trajet pas encore parti.
function peutSuivre(resa: Reservation) {
  if (resa.statut !== "confirmed" || !resa.trajet_detail) return false
  return new Date(resa.trajet_detail.depart_datetime).getTime() > Date.now()
}

async function load() {
  loading.value = true
  errorMessage.value = ""
  try {
    const { data } = await reservationsApi.list()
    reservations.value = Array.isArray(data.data) ? data.data : data.data ? [data.data] : []
  } catch (err: any) {
    errorMessage.value = err.response?.data?.error?.message || err.message || "Erreur lors du chargement des réservations."
    reservations.value = []
  } finally {
    loading.value = false
  }
}

async function annuler(id: string) {
  try {
    await reservationsApi.annuler(id)
    await load()
  } catch (err: any) {
    errorMessage.value = err.response?.data?.error?.message || "Erreur lors de l'annulation."
  }
}

// ── Suivi avant départ ─────────────────────────────────────────────────
const suiviOpen = ref(false)
const selectedResa = ref<Reservation | null>(null)
const derniPosition = ref<PositionGPS | null>(null)
const tempsRestant = ref("")
const departEstDepasse = ref(false)
let intervalId: number | undefined

function formaterCompteARebours(depart: Date) {
  const diffMs = depart.getTime() - Date.now()

  if (diffMs <= 0) {
    departEstDepasse.value = true
    tempsRestant.value = "Le véhicule devrait déjà être arrivé"
    return
  }
  departEstDepasse.value = false

  const heures = Math.floor(diffMs / (1000 * 60 * 60))
  const minutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60))

  if (heures > 0) {
    tempsRestant.value = `${heures}h ${minutes}min avant le départ`
  } else {
    tempsRestant.value = `${minutes} min avant le départ`
  }
}

async function ouvrirSuivi(resa: Reservation) {
  selectedResa.value = resa
  derniPosition.value = null
  suiviOpen.value = true

  const trajet = resa.trajet_detail
  if (trajet) {
    formaterCompteARebours(new Date(trajet.depart_datetime))
  }

  const vehiculeId = trajet?.moyen_transport
  if (vehiculeId) {
    try {
      const { data } = await geolocalisationApi.list({ moyen_transport: vehiculeId })
      derniPosition.value = data.data?.[0] || null
    } catch {
      derniPosition.value = null
    }
  }

  intervalId = window.setInterval(() => {
    if (selectedResa.value?.trajet_detail) {
      formaterCompteARebours(new Date(selectedResa.value.trajet_detail.depart_datetime))
    }
  }, 30000)
}

function fermerSuivi() {
  suiviOpen.value = false
  if (intervalId) clearInterval(intervalId)
}

onMounted(load)
onUnmounted(() => {
  if (intervalId) clearInterval(intervalId)
})
</script>

<template>
  <h1 class="text-h4 font-weight-bold mb-6">Mes réservations</h1>

  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <v-alert v-else-if="errorMessage" type="error" variant="tonal" rounded="lg">{{ errorMessage }}</v-alert>

  <template v-else>
    <v-row>
      <v-col v-for="resa in reservations" :key="resa.id" cols="12" md="6">
        <v-card class="soft-card" rounded="xl">
          <v-card-item>
            <div class="d-flex justify-space-between align-start">
              <div class="d-flex align-center ga-2">
                <span class="text-h5">{{ getEmoji(resa.trajet_detail?.moyen_transport_type) }}</span>
                <div>
                  <div v-if="resa.trajet_detail" class="text-subtitle-1 font-weight-bold">
                    {{ resa.trajet_detail.depart_lieu }} → {{ resa.trajet_detail.arrivee_lieu }}
                  </div>
                  <div class="text-body-2 text-medium-emphasis">{{ resa.nombre_places }} place(s)</div>
                </div>
              </div>
              <v-chip :color="statutColor[resa.statut] || 'default'" variant="tonal" size="small">
                {{ resa.statut }}
              </v-chip>
            </div>

            <div v-if="resa.paiement" class="d-flex align-center ga-2 text-body-2 text-medium-emphasis mt-3">
              <v-icon icon="mdi-credit-card-outline" size="18" />
              Paiement {{ resa.paiement.statut }} ({{ resa.paiement.methode }})
            </div>
          </v-card-item>

          <v-card-actions class="px-4 pb-4 ga-2">
            <v-btn
              v-if="peutSuivre(resa)"
              variant="tonal"
              color="secondary"
              size="small"
              rounded="lg"
              @click="ouvrirSuivi(resa)"
            >
              <v-icon start icon="mdi-map-marker-radius" size="18" /> Où est mon véhicule ?
            </v-btn>
            <v-btn
              v-if="resa.statut !== 'cancelled'"
              variant="tonal"
              color="error"
              size="small"
              rounded="lg"
              @click="annuler(resa.id)"
            >
              <v-icon start icon="mdi-close-circle-outline" size="18" /> Annuler
            </v-btn>
          </v-card-actions>
        </v-card>
      </v-col>

      <v-col v-if="!reservations.length" cols="12">
        <v-alert type="info" variant="tonal" rounded="lg">Aucune réservation pour le moment.</v-alert>
      </v-col>
    </v-row>
  </template>

  <v-dialog v-model="suiviOpen" max-width="480" @update:model-value="(v) => !v && fermerSuivi()">
    <v-card v-if="selectedResa?.trajet_detail" class="soft-card" rounded="xl">
      <v-card-item class="gradient-secondary rounded-t-xl pa-6">
        <div class="text-h4 text-center mb-1">{{ getEmoji(selectedResa.trajet_detail.moyen_transport_type) }}</div>
        <div class="text-subtitle-1 font-weight-bold text-center">
          Départ : {{ selectedResa.trajet_detail.depart_lieu }}
        </div>
        <div class="text-caption text-center text-medium-emphasis">
          {{ new Date(selectedResa.trajet_detail.depart_datetime).toLocaleString("fr-TN") }}
        </div>
      </v-card-item>

      <v-card-text class="pa-5">
        <v-chip :color="departEstDepasse ? 'warning' : 'primary'" variant="tonal" size="large" class="mb-4">
          <v-icon start icon="mdi-clock-outline" />
          {{ tempsRestant }}
        </v-chip>

        <v-divider class="my-4" />

        <div v-if="derniPosition" class="d-flex align-center ga-2 text-body-2">
          <v-icon icon="mdi-crosshairs-gps" color="success" size="18" />
          <span>
            Position actuelle du véhicule : {{ derniPosition.latitude }}, {{ derniPosition.longitude }}
            <br />
            <span class="text-medium-emphasis">
              Mise à jour à {{ new Date(derniPosition.date_heure).toLocaleTimeString("fr-TN") }}
            </span>
          </span>
        </div>
        <div v-else class="text-body-2 text-medium-emphasis">
          <v-icon icon="mdi-crosshairs-gps-off" size="18" />
          Le chauffeur n'a pas encore partagé sa position.
        </div>
      </v-card-text>

      <v-card-actions class="px-4 pb-4">
        <v-spacer />
        <v-btn variant="tonal" rounded="lg" @click="fermerSuivi">Fermer</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>