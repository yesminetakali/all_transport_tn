<script setup lang="ts">
import { ref, onMounted, computed } from "vue"
import { useRoute, useRouter } from "vue-router"
import { trajetsApi, reservationsApi, paiementsApi } from "@/api/endpoints"
import type { Trajet } from "@/types/models"

const route = useRoute()
const router = useRouter()
const trajet = ref<Trajet | null>(null)
const nombrePlaces = ref(1)
const methodePaiement = ref("carte")
const loading = ref(true)
const submitting = ref(false)
const errorMessage = ref("")
const loadError = ref("")

const isComplet = computed(() => {
  if (!trajet.value) return false
  return trajet.value.is_complet !== undefined ? trajet.value.is_complet : trajet.value.places_disponibles === 0
})

const montantTotal = computed(() => {
  if (!trajet.value) return "0.00"
  return (parseFloat(trajet.value.cout) * nombrePlaces.value).toFixed(2)
})

const paymentOptions = [
  { value: "carte", label: "Carte bancaire", icon: "mdi-credit-card-outline" },
  { value: "credit_tel", label: "Crédit téléphonique", icon: "mdi-cellphone" },
  { value: "abonnement", label: "Abonnement", icon: "mdi-ticket-confirmation-outline" },
]

onMounted(async () => {
  try {
    const { data } = await trajetsApi.detail(route.params.id as string)
    if (!data?.data) {
      loadError.value = "Réponse du serveur invalide (trajet introuvable)."
      return
    }
    trajet.value = data.data
  } catch (err: any) {
    const statusCode = err.response?.status || "Unknown"
    const errorMsg = err.response?.data?.error?.message || err.message || "Impossible de charger ce trajet."
    loadError.value = `[${statusCode}] ${errorMsg}`
  } finally {
    loading.value = false
  }
})

async function reserver() {
  if (!trajet.value) return
  errorMessage.value = ""
  submitting.value = true
  try {
    const { data: resa } = await reservationsApi.create(trajet.value.id, nombrePlaces.value)
    if (!resa?.data?.id) throw new Error("La réservation n'a pas retourné d'identifiant valide.")

    const montant = (parseFloat(trajet.value.cout) * nombrePlaces.value).toFixed(2)
    const { data: paiement } = await paiementsApi.create(resa.data.id, montant, methodePaiement.value)
    if (!paiement?.data?.id) throw new Error("Le paiement n'a pas retourné d'identifiant valide.")

    await paiementsApi.confirmer(paiement.data.id)
    router.push({ name: "reservations" })
  } catch (err: any) {
    const statusCode = err.response?.status || "Unknown"
    const errorMsg = err.response?.data?.error?.message || err.message || "Erreur lors de la réservation."
    errorMessage.value = `[${statusCode}] ${errorMsg}`
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <v-alert v-else-if="loadError" type="error" variant="tonal" rounded="lg">{{ loadError }}</v-alert>

  <v-row v-else-if="trajet" justify="center">
    <v-col cols="12" md="7" lg="6">
      <v-card class="soft-card mb-4" rounded="xl">
        <v-card-item class="gradient-secondary rounded-t-xl pa-6">
          <div class="d-flex align-center ga-2 text-h6 font-weight-bold">
            <v-icon icon="mdi-map-marker-path" />
            {{ trajet.depart_lieu }} → {{ trajet.arrivee_lieu }}
          </div>
        </v-card-item>

        <v-card-text class="pa-5">
          <v-row dense>
            <v-col cols="6">
              <div class="text-caption text-medium-emphasis">Départ</div>
              <div class="text-body-2 font-weight-medium">
                {{ new Date(trajet.depart_datetime).toLocaleString("fr-TN") }}
              </div>
            </v-col>
            <v-col cols="6">
              <div class="text-caption text-medium-emphasis">Arrivée</div>
              <div class="text-body-2 font-weight-medium">
                {{ new Date(trajet.arrivee_datetime).toLocaleString("fr-TN") }}
              </div>
            </v-col>
            <v-col v-if="trajet.distance" cols="6">
              <div class="text-caption text-medium-emphasis">Distance</div>
              <div class="text-body-2 font-weight-medium">{{ trajet.distance }} km</div>
            </v-col>
            <v-col cols="6">
              <div class="text-caption text-medium-emphasis">Type</div>
              <div class="text-body-2 font-weight-medium">{{ trajet.moyen_transport_type || "—" }}</div>
            </v-col>
            <v-col cols="6">
              <div class="text-caption text-medium-emphasis">Coût / place</div>
              <div class="text-body-2 font-weight-medium">{{ trajet.cout }} TND</div>
            </v-col>
            <v-col cols="6">
              <v-chip :color="isComplet ? 'error' : 'success'" variant="tonal" size="small">
                {{ isComplet ? "Complet" : `${trajet.places_disponibles} places` }}
              </v-chip>
            </v-col>
          </v-row>
        </v-card-text>
      </v-card>

      <v-card v-if="!isComplet" class="soft-card" rounded="xl">
        <v-card-item>
          <v-card-title class="text-subtitle-1 font-weight-bold">Réserver ce trajet</v-card-title>
        </v-card-item>
        <v-card-text>
          <v-text-field
            v-model.number="nombrePlaces"
            type="number"
            label="Nombre de places"
            min="1"
            :max="trajet.places_disponibles"
            class="mb-3"
          />

          <div class="text-subtitle-2 font-weight-medium mb-2">Méthode de paiement</div>
          <v-item-group v-model="methodePaiement" class="d-flex flex-column ga-2 mb-4">
            <v-item v-for="opt in paymentOptions" :key="opt.value" :value="opt.value" v-slot="{ isSelected, toggle }">
              <v-card
                :class="['payment-option', 'soft-card', { 'payment-selected': isSelected }]"
                rounded="lg"
                @click="toggle"
              >
                <v-card-text class="d-flex align-center ga-3 py-3">
                  <v-icon :icon="opt.icon" :color="isSelected ? 'primary' : 'medium-emphasis'" />
                  <span class="text-body-2 font-weight-medium">{{ opt.label }}</span>
                  <v-spacer />
                  <v-icon v-if="isSelected" icon="mdi-check-circle" color="primary" />
                </v-card-text>
              </v-card>
            </v-item>
          </v-item-group>

          <v-alert v-if="errorMessage" type="error" variant="tonal" rounded="lg" class="mb-4">
            {{ errorMessage }}
          </v-alert>

          <div class="d-flex justify-space-between align-center mb-4">
            <span class="text-body-1 font-weight-medium">Total</span>
            <span class="text-h6 font-weight-bold text-primary">{{ montantTotal }} TND</span>
          </div>

          <v-btn block size="large" class="gradient-primary" :loading="submitting" @click="reserver">
            Réserver et payer
          </v-btn>
        </v-card-text>
      </v-card>

      <v-alert v-else type="error" variant="tonal" rounded="lg">Ce trajet est complet.</v-alert>
    </v-col>
  </v-row>

  <v-alert v-else type="error" variant="tonal" rounded="lg">
    Trajet introuvable ou réponse invalide du serveur.
  </v-alert>
</template>

<style scoped>
.payment-option {
  cursor: pointer;
  border: 2px solid transparent !important;
  transition: border-color 0.2s ease;
}
.payment-selected {
  border-color: rgb(var(--v-theme-primary)) !important;
}
</style>