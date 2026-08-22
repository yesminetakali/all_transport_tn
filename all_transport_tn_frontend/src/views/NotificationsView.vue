<script setup lang="ts">
import { ref, onMounted, computed } from "vue"
import { notificationsApi } from "@/api/endpoints"
import type { Notification } from "@/types/models"

const notifications = ref<Notification[]>([])
const loading = ref(true)
const marking = ref(false)

const nonLues = computed(() => notifications.value.filter((n) => !n.is_read).length)

const typeIcon: Record<string, string> = {
  trip_update: "mdi-bus-alert",
  reservation: "mdi-ticket-confirmation-outline",
  promotion: "mdi-tag-outline",
  system: "mdi-cog-outline",
}

async function load() {
  loading.value = true
  const { data } = await notificationsApi.list()
  notifications.value = data.data
  loading.value = false
}

async function marquerLue(id: string) {
  await notificationsApi.marquerLue(id)
  await load()
}

async function toutMarquer() {
  marking.value = true
  try {
    await notificationsApi.toutMarquerLu()
    await load()
  } finally {
    marking.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="d-flex justify-space-between align-center mb-6 flex-wrap ga-3">
    <div>
      <h1 class="text-h4 font-weight-bold">Notifications</h1>
      <p class="text-medium-emphasis ma-0">{{ nonLues }} non lue(s)</p>
    </div>
    <v-btn
      v-if="nonLues > 0"
      variant="tonal"
      color="primary"
      rounded="lg"
      :loading="marking"
      @click="toutMarquer"
    >
      <v-icon start icon="mdi-check-all" /> Tout marquer lu
    </v-btn>
  </div>

  <div v-if="loading" class="d-flex justify-center py-8">
    <v-progress-circular indeterminate color="primary" />
  </div>

  <div v-else class="d-flex flex-column ga-3">
    <v-card
      v-for="notif in notifications"
      :key="notif.id"
      class="soft-card"
      :class="{ 'notif-unread': !notif.is_read }"
      rounded="xl"
    >
      <v-card-item>
        <div class="d-flex align-start ga-3">
          <v-avatar :color="notif.is_read ? 'grey-lighten-3' : 'primary'" size="42">
            <v-icon
              :icon="typeIcon[notif.type] || 'mdi-bell-outline'"
              :color="notif.is_read ? 'medium-emphasis' : 'white'"
              size="22"
            />
          </v-avatar>
          <div class="flex-grow-1">
            <div class="d-flex justify-space-between align-start">
              <span class="text-subtitle-2 font-weight-bold">{{ notif.titre }}</span>
              <v-chip v-if="!notif.is_read" color="primary" size="x-small" variant="flat">Nouveau</v-chip>
            </div>
            <p class="text-body-2 text-medium-emphasis mb-2 mt-1">{{ notif.message }}</p>
            <v-btn
              v-if="!notif.is_read"
              size="x-small"
              variant="text"
              color="primary"
              @click="marquerLue(notif.id)"
            >
              Marquer comme lue
            </v-btn>
          </div>
        </div>
      </v-card-item>
    </v-card>

    <v-alert v-if="!notifications.length" type="info" variant="tonal" rounded="lg">
      Aucune notification.
    </v-alert>
  </div>
</template>

<style scoped>
.notif-unread {
  border-left: 4px solid rgb(var(--v-theme-primary)) !important;
}
</style>