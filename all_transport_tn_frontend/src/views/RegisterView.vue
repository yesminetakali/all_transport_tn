<script setup lang="ts">
import { ref, computed } from "vue"
import { useRouter } from "vue-router"
import { authApi } from "@/api/endpoints"

type Role = "passenger" | "driver"

const router = useRouter()
const errorMessage = ref("")
const loading = ref(false)
const role = ref<Role>("passenger")

const form = ref({
  email: "",
  first_name: "",
  last_name: "",
  phone: "",
  cin: "",
  password: "",
  password_confirm: "",
  license_number: "",
  license_expiry: "",
  years_of_experience: 0,
})

const roleLabel = computed(() => (role.value === "driver" ? "chauffeur" : "passager"))

function extractErrorMessage(err: any): string {
  const errorData = err.response?.data?.error
  if (errorData?.details && typeof errorData.details === "object") {
    return Object.entries(errorData.details)
      .map(([field, msgs]) => `${field} : ${(msgs as string[]).join(", ")}`)
      .join(" | ")
  }
  return errorData?.message || "Erreur lors de l'inscription."
}

async function handleRegister() {
  errorMessage.value = ""
  loading.value = true
  try {
    if (role.value === "passenger") {
      await authApi.registerPassenger({
        email: form.value.email,
        first_name: form.value.first_name,
        last_name: form.value.last_name,
        phone: form.value.phone,
        cin: form.value.cin,
        password: form.value.password,
        password_confirm: form.value.password_confirm,
      })
    } else {
      await authApi.registerDriver({
        email: form.value.email,
        first_name: form.value.first_name,
        last_name: form.value.last_name,
        phone: form.value.phone,
        cin: form.value.cin,
        password: form.value.password,
        password_confirm: form.value.password_confirm,
        license_number: form.value.license_number,
        license_expiry: form.value.license_expiry,
        years_of_experience: form.value.years_of_experience,
      })
    }
    router.push({ name: "login" })
  } catch (err: any) {
    errorMessage.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="fill-height" fluid>
    <v-row align="center" justify="center">
      <v-col cols="12" sm="10" md="6" lg="5">
        <v-card class="soft-card pa-4" rounded="xl">
          <v-card-item class="text-center pt-4">
            <v-card-title class="text-h5 font-weight-bold">Inscription</v-card-title>
          </v-card-item>

          <v-card-text>
            <v-btn-toggle v-model="role" mandatory rounded="lg" class="mb-5 w-100" divided>
              <v-btn value="passenger" class="flex-1-1-0">
                <v-icon start icon="mdi-account" /> Passager
              </v-btn>
              <v-btn value="driver" class="flex-1-1-0">
                <v-icon start icon="mdi-steering" /> Chauffeur
              </v-btn>
            </v-btn-toggle>

            <v-form @submit.prevent="handleRegister">
              <v-row dense>
                <v-col cols="12"><v-text-field v-model="form.email" label="Email" type="email" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.first_name" label="Prénom" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.last_name" label="Nom" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.phone" label="Téléphone" placeholder="+216XXXXXXXX" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.cin" label="CIN" maxlength="8" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.password" label="Mot de passe" type="password" required /></v-col>
                <v-col cols="6"><v-text-field v-model="form.password_confirm" label="Confirmer" type="password" required /></v-col>

                <template v-if="role === 'driver'">
                  <v-col cols="12"><v-divider class="my-2" /><div class="text-subtitle-2 text-medium-emphasis mb-2">Infos chauffeur</div></v-col>
                  <v-col cols="12"><v-text-field v-model="form.license_number" label="N° permis" required /></v-col>
                  <v-col cols="6"><v-text-field v-model="form.license_expiry" label="Expiration permis" type="date" required /></v-col>
                  <v-col cols="6"><v-text-field v-model.number="form.years_of_experience" label="Années d'expérience" type="number" min="0" /></v-col>
                </template>
              </v-row>

              <v-alert v-if="errorMessage" type="error" density="compact" variant="tonal" class="my-3" rounded="lg">
                {{ errorMessage }}
              </v-alert>

              <v-btn type="submit" block size="large" class="gradient-primary mt-2" :loading="loading">
                S'inscrire comme {{ roleLabel }}
              </v-btn>
            </v-form>
          </v-card-text>

          <v-card-actions class="justify-center pb-4">
            <span class="text-body-2">Déjà un compte ?</span>
            <RouterLink to="/login" class="text-primary font-weight-medium ml-1">Se connecter</RouterLink>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>