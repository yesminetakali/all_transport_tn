import apiClient from "./client"
import type {
  ApiResponse, User, DriverProfile, OperatorProfile, Subscription,
  MoyenTransport, Trajet, Reservation, Paiement, PositionGPS,
  Notification, Maintenance, DocumentVehicule, FicheVehicule,
} from "@/types/models"

// ── Auth / Users ─────────────────────────────────────────────────────
export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post<{ access: string; refresh: string; user: User }>("/users/login/", { email, password }),

  logout: (refresh: string) => apiClient.post("/users/logout/", { refresh }),

  registerPassenger: (payload: Record<string, unknown>) =>
    apiClient.post<ApiResponse<User>>("/users/register/", payload),

  registerDriver: (payload: Record<string, unknown>) =>
    apiClient.post<ApiResponse<User>>("/users/register/driver/", payload),

  registerOperator: (payload: Record<string, unknown>) =>
    apiClient.post<ApiResponse<User>>("/users/register/operator/", payload),

  me: () => apiClient.get<ApiResponse<User>>("/users/me/"),

  updateMe: (payload: Partial<User>) => apiClient.patch<ApiResponse<User>>("/users/me/", payload),

  changePassword: (old_password: string, new_password: string) =>
    apiClient.post("/users/me/change-password/", { old_password, new_password }),

  mySubscriptions: () => apiClient.get<ApiResponse<Subscription[]>>("/users/me/subscriptions/"),
  acheterAbonnement: (type: string) =>
    apiClient.post<ApiResponse<Subscription>>("/users/me/subscriptions/", { type }),
}
export const driversApi = {
  list: () => apiClient.get<ApiResponse<DriverProfile[]>>("/users/drivers/"),
  detail: (id: string) => apiClient.get<ApiResponse<DriverProfile>>(`/users/drivers/${id}/`),
}

export const operatorsApi = {
  list: () => apiClient.get<ApiResponse<OperatorProfile[]>>("/users/operators/"),
  detail: (id: string) => apiClient.get<ApiResponse<OperatorProfile>>(`/users/operators/${id}/`),
}

// ── Transport ────────────────────────────────────────────────────────
export const transportApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<MoyenTransport[]>>("/moyens-transport/", { params }),
  detail: (id: string) => apiClient.get<ApiResponse<MoyenTransport>>(`/moyens-transport/${id}/`),
  create: (payload: Partial<MoyenTransport>) =>
    apiClient.post<ApiResponse<MoyenTransport>>("/moyens-transport/", payload),
  update: (id: string, payload: Partial<MoyenTransport>) =>
    apiClient.patch<ApiResponse<MoyenTransport>>(`/moyens-transport/${id}/`, payload),
  delete: (id: string) => apiClient.delete(`/moyens-transport/${id}/`),
}

// ── Trajets ──────────────────────────────────────────────────────────
export const trajetsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<Trajet[]>>("/trajets/", { params }),
  detail: (id: string) => apiClient.get<ApiResponse<Trajet>>(`/trajets/${id}/`),
  create: (payload: Partial<Trajet>) => apiClient.post<ApiResponse<Trajet>>("/trajets/", payload),
  update: (id: string, payload: Partial<Trajet>) =>
    apiClient.patch<ApiResponse<Trajet>>(`/trajets/${id}/`, payload),
  delete: (id: string) => apiClient.delete(`/trajets/${id}/`),
}

// ── Réservations & Paiements ─────────────────────────────────────────
export const reservationsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<Reservation[]>>("/reservations/", { params }),
  detail: (id: string) => apiClient.get<ApiResponse<Reservation>>(`/reservations/${id}/`),
  create: (trajet: string, nombre_places: number) =>
    apiClient.post<ApiResponse<Reservation>>("/reservations/", { trajet, nombre_places }),
  annuler: (id: string) => apiClient.post<ApiResponse<Reservation>>(`/reservations/${id}/annuler/`),
}

export const paiementsApi = {
  create: (reservation: string, montant: string, methode: string) =>
    apiClient.post<ApiResponse<Paiement>>("/reservations/paiements/", { reservation, montant, methode }),
  confirmer: (id: string) =>
    apiClient.post<ApiResponse<Paiement>>(`/reservations/paiements/${id}/confirmer/`),
  echouer: (id: string) =>
    apiClient.post<ApiResponse<Paiement>>(`/reservations/paiements/${id}/echouer/`),
  payerAbonnement: (id: string) =>
    apiClient.post<ApiResponse<Paiement>>(`/reservations/paiements/${id}/payer-abonnement/`),
}

// ── Géolocalisation ──────────────────────────────────────────────────
export const geolocalisationApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<PositionGPS[]>>("/geolocalisation/positions/", { params }),
  create: (payload: { moyen_transport: string; latitude: number; longitude: number }) =>
    apiClient.post<ApiResponse<PositionGPS>>("/geolocalisation/positions/", payload),
  dernieresPositions: () =>
    apiClient.get<ApiResponse<PositionGPS[]>>("/geolocalisation/positions/dernieres-positions/"),
}

// ── Notifications ────────────────────────────────────────────────────
export const notificationsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<Notification[]>>("/notifications/", { params }),
  marquerLue: (id: string) =>
    apiClient.post<ApiResponse<Notification>>(`/notifications/${id}/marquer-lue/`),
  toutMarquerLu: () => apiClient.post("/notifications/tout-marquer-lu/"),
}

// ── Inventaire ───────────────────────────────────────────────────────
export const inventaireApi = {
  vehicules: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<FicheVehicule[]>>("/inventaire/vehicules/", { params }),
  vehiculeDetail: (id: string) =>
    apiClient.get<ApiResponse<FicheVehicule>>(`/inventaire/vehicules/${id}/`),
  maintenances: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<Maintenance[]>>("/inventaire/maintenances/", { params }),
  createMaintenance: (payload: Partial<Maintenance>) =>
    apiClient.post<ApiResponse<Maintenance>>("/inventaire/maintenances/", payload),
  documents: (params?: Record<string, unknown>) =>
    apiClient.get<ApiResponse<DocumentVehicule[]>>("/inventaire/documents/", { params }),
  createDocument: (payload: Partial<DocumentVehicule>) =>
    apiClient.post<ApiResponse<DocumentVehicule>>("/inventaire/documents/", payload),
}
