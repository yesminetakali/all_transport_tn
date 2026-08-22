<script setup lang="ts">
import { ref, onMounted, computed } from "vue"
import { transportApi, trajetsApi, geolocalisationApi } from "@/api/endpoints"
import { useAuthStore } from "@/stores/auth"
import type { MoyenTransport, Trajet, PositionGPS } from "@/types/models"

const auth = useAuthStore()
const tousLesVehicules = ref<MoyenTransport[]>([])
const tousLesTrajets = ref<Trajet[]>([])
const historiquePositions = ref<PositionGPS[]>([])
const loading = ref(true)
const sendingPosition = ref(false)
const positionMessage = ref("")

async function loadData() {
  loading.value = true
  const [vRes, tRes] = await Promise.all([transportApi.list(), trajetsApi.list()])
  tousLesVehicules.value = vRes.data.data
  tousLesTrajets.value = tRes.data.data
  loading.value = false
}

const mesVehicules = computed(() =>
  tousLesVehicules.value.filter((v) => v.chauffeur_actuel === auth.user?.driver_profile_id)
)

const mesTrajetsAVenir = computed(() => {
  const mesVehiculeIds = mesVehicules.value.map((v) => v.id)
  return tousLesTrajets.value.filter((t) => {
    const hasVehicle = mesVehiculeIds.includes(t.moyen_transport ?? "")
    return hasVehicle && t.etat !== "completed" && t.etat !== "cancelled"
  })
})

async function chargerHistoriquePositions(vehiculeId: string) {
  const { data } = await geolocalisationApi.list({ moyen_transport: vehiculeId })
  historiquePositions.value = data.data
}

async function envoyerPosition(vehiculeId: string) {
  sendingPosition.value = true
  positionMessage.value = ""
  if (!navigator.geolocation) {
    positionMessage.value = "Géolocalisation non supportée par ce navigateur."
    sendingPosition.value = false
    return
  }
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      try {
        await geolocalisationApi.create({
          moyen_transport: vehiculeId,
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
        })
        positionMessage.value = "✔ Position envoyée avec succès."
        await chargerHistoriquePositions(vehiculeId)
      } catch {
        positionMessage.value = "Erreur lors de l'envoi de la position."
      } finally {
        sendingPosition.value = false
      }
    },
    () => {
      positionMessage.value = "Impossible d'obtenir la position GPS."
      sendingPosition.value = false
    },
  )
}

async function changerEtatTrajet(trajet: Trajet, etat: string) {
  await trajetsApi.update(trajet.id, { etat } as any)
  await loadData()
}

onMounted(loadData)
</script>

<template>
  <h1 class="text-h4 font-weight-bold mb-6">Tableau de bord — Chauffeur</h1>

  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <template v-else>
    <v-alert v-if="positionMessage" :type="positionMessage.startsWith('✔') ? 'success' : 'error'" variant="tonal" rounded="lg" class="mb-4">
      {{ positionMessage }}
    </v-alert>

    <h2 class="text-h6 font-weight-bold mb-4">Mon véhicule</h2>
    <v-row class="mb-6">
      <v-col v-for="v in mesVehicules" :key="v.id" cols="12" sm="6" lg="4">
        <v-card class="soft-card" rounded="xl">
          <v-card-item>
            <v-card-title class="text-subtitle-1 font-weight-bold">{{ v.type }} — {{ v.immatriculation }}</v-card-title>
            <v-card-subtitle>Statut : {{ v.statut }}</v-card-subtitle>
          </v-card-item>
          <v-card-text>
            <div class="text-body-2 text-medium-emphasis mb-3">
              <v-icon icon="mdi-map-marker-outline" size="16" /> {{ v.ville_actuelle || "—" }}
            </div>
            <v-btn block class="gradient-primary mb-2" :loading="sendingPosition" @click="envoyerPosition(v.id)">
              <v-icon start icon="mdi-crosshairs-gps" /> Envoyer ma position
            </v-btn>
            <v-btn block variant="tonal" color="secondary" rounded="lg" @click="chargerHistoriquePositions(v.id)">
              Voir l'historique GPS
            </v-btn>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col v-if="!mesVehicules.length" cols="12">
        <v-alert type="info" variant="tonal" rounded="lg">Aucun véhicule ne vous est affecté pour le moment.</v-alert>
      </v-col>
    </v-row>

    <template v-if="historiquePositions.length">
      <h2 class="text-h6 font-weight-bold mb-4">Historique des positions</h2>
      <v-card class="soft-card mb-6" rounded="xl">
        <v-list density="compact">
          <v-list-item v-for="p in historiquePositions" :key="p.id">
            <v-icon start icon="mdi-map-marker" size="16" color="primary" />
            {{ new Date(p.date_heure).toLocaleString("fr-TN") }} — ({{ p.latitude }}, {{ p.longitude }})
          </v-list-item>
        </v-list>
      </v-card>
    </template>

    <h2 class="text-h6 font-weight-bold mb-4">Mes trajets à venir</h2>
    <v-row>
      <v-col v-for="t in mesTrajetsAVenir" :key="t.id" cols="12" sm="6" lg="4">
        <v-card class="soft-card" rounded="xl">
          <v-card-item>
            <v-card-title class="text-subtitle-1 font-weight-bold">{{ t.depart_lieu }} → {{ t.arrivee_lieu }}</v-card-title>
            <v-card-subtitle>{{ new Date(t.depart_datetime).toLocaleString("fr-TN") }}</v-card-subtitle>
          </v-card-item>
          <v-card-text>
            <div class="text-body-2 text-medium-emphasis mb-3">{{ t.places_disponibles }} places dispo — Statut : {{ t.etat }}</div>
            <v-btn v-if="t.etat === 'scheduled'" block class="gradient-secondary" @click="changerEtatTrajet(t, 'ongoing')">
              Démarrer le trajet
            </v-btn>
            <v-btn v-if="t.etat === 'ongoing'" block class="gradient-primary" @click="changerEtatTrajet(t, 'completed')">
              Marquer terminé
            </v-btn>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col v-if="!mesTrajetsAVenir.length" cols="12">
        <v-alert type="info" variant="tonal" rounded="lg">Aucun trajet à venir.</v-alert>
      </v-col>
    </v-row>
  </template>
</template>