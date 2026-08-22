<script setup lang="ts">
import { ref } from "vue"
import { useRouter } from "vue-router"
import { useAuthStore } from "@/stores/auth"

const email = ref("")
const password = ref("")
const errorMessage = ref("")
const loading = ref(false)

const auth = useAuthStore()
const router = useRouter()

function extractLoginErrorMessage(err: unknown): string {
  const error = err as {
    response?: { data?: { detail?: string; message?: string; error?: { message?: string }; non_field_errors?: string[]; errors?: Record<string, unknown> } }
    code?: string
    message?: string
  }

  const responseData = error.response?.data

  if (typeof responseData?.detail === "string" && responseData.detail.trim()) {
    return responseData.detail
  }

  if (typeof responseData?.message === "string" && responseData.message.trim()) {
    return responseData.message
  }

  if (typeof responseData?.error?.message === "string" && responseData.error.message.trim()) {
    return responseData.error.message
  }

  if (Array.isArray(responseData?.non_field_errors) && responseData.non_field_errors.length > 0) {
    return responseData.non_field_errors[0]
  }

  if (responseData?.errors && typeof responseData.errors === "object") {
    const flattenedErrors = Object.values(responseData.errors)
      .flatMap((value) => (Array.isArray(value) ? value : [value]))
      .filter((value): value is string => typeof value === "string")

    if (flattenedErrors.length > 0) {
      return flattenedErrors[0]
    }
  }

  if (error.code === "ERR_NETWORK" || error.message?.includes("ERR_CONNECTION_REFUSED")) {
    return "Le serveur backend est indisponible. Vérifiez l'URL API et le service backend."
  }

  return "Email ou mot de passe incorrect."
}

async function handleLogin() {
  errorMessage.value = ""
  loading.value = true
  try {
    await auth.login(email.value, password.value)
    if (auth.role === "operator") {
      router.push({ name: "operator-dashboard" })
    } else if (auth.role === "driver") {
      router.push({ name: "driver-dashboard" })
    } else if (auth.role === "admin") {
      router.push({ name: "admin-dashboard" })
    } else {
      router.push({ name: "trajets" })
    }
  } catch (err: unknown) {
    errorMessage.value = extractLoginErrorMessage(err)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="fill-height" fluid>
    <v-row align="center" justify="center">
      <v-col cols="12" sm="8" md="5" lg="4">
        <v-card class="soft-card pa-4" rounded="xl">
          <v-card-item class="text-center pt-6">
            <div class="mx-auto mb-3 gradient-primary rounded-circle d-flex align-center justify-center" style="width:64px;height:64px">
              <v-icon icon="mdi-bus-side" size="32" color="white" />
            </div>
            <v-card-title class="text-h5 font-weight-bold">Connexion</v-card-title>
            <v-card-subtitle>all_transport_tn</v-card-subtitle>
          </v-card-item>

          <v-card-text>
            <v-form @submit.prevent="handleLogin">
              <v-text-field
                v-model="email"
                label="Email"
                type="email"
                prepend-inner-icon="mdi-email-outline"
                required
                class="mb-2"
              />
              <v-text-field
                v-model="password"
                label="Mot de passe"
                type="password"
                prepend-inner-icon="mdi-lock-outline"
                required
                class="mb-2"
              />

              <v-alert v-if="errorMessage" type="error" density="compact" variant="tonal" class="mb-4" rounded="lg">
                {{ errorMessage }}
              </v-alert>

              <v-btn
                type="submit"
                block
                size="large"
                class="gradient-primary"
                :loading="loading"
              >
                Se connecter
              </v-btn>
            </v-form>
          </v-card-text>

          <v-card-actions class="justify-center pb-4">
            <span class="text-body-2">Pas de compte ?</span>
            <RouterLink to="/register" class="text-primary font-weight-medium ml-1">S'inscrire</RouterLink>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>