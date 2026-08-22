export type UserRole = "admin" | "driver" | "passenger" | "operator"

export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  phone: string
  cin: string
  role: UserRole
  governorate: string | null
  date_of_birth: string | null
  avatar: string | null
  is_verified: boolean
  date_joined: string
  driver_profile_id: string | null
  operator_profile_id: string | null
}

export interface DriverProfile {
  id: string
  user: User
  license_number: string
  license_expiry: string
  years_of_experience: number
  is_available: boolean
  rating: string
  operator: string | null
}

export interface OperatorProfile {
  id: string
  user: User
  organisation_name: string
  organisation_type: "transtu" | "sncft" | "louage" | "private"
  matricule_fiscal: string | null
  is_verified_operator: boolean
}

export interface Subscription {
  id: string
  type: "mensuel" | "trimestriel" | "annuel" | "etudiant"
  status: "pending" | "active" | "expired" | "cancelled"
  date_debut: string
  date_fin: string
  montant: string
  is_valid: boolean
  created_at: string
}

export interface MoyenTransport {
  id: string
  type: "bus" | "louage" | "train" | "taxi"
  capacite: number
  statut: "en_service" | "hors_service" | "maintenance"
  operator: string
  operator_detail?: OperatorProfile
  chauffeur_actuel: string | null
  ville_actuelle: string | null
  immatriculation: string | null
  marque: string
  modele: string
  is_disponible: boolean
  created_at: string
  updated_at: string
}

export interface Trajet {
  id: string
  depart_lieu: string
  depart_datetime: string
  arrivee_lieu: string
  arrivee_datetime: string
  duree?: string | null
  distance?: string
  cout: string
  etat: "scheduled" | "ongoing" | "completed" | "cancelled" | "delayed"
  moyen_transport?: string
  moyen_transport_detail?: MoyenTransport
  moyen_transport_type?: string
  places_disponibles: number
  is_complet?: boolean
  created_at?: string
  updated_at?: string
}

export interface Paiement {
  id: string
  reservation: string
  montant: string
  methode: "carte" | "especes" | "credit_tel" | "abonnement"
  statut: "pending" | "reussi" | "echoue"
  reference_transaction: string | null
  created_at: string
}

export interface Reservation {
  id: string
  user: string
  trajet: string
  trajet_detail?: Trajet
  nombre_places: number
  statut: "pending" | "confirmed" | "cancelled" | "completed" | "refunded"
  paiement: Paiement | null
  created_at: string
  updated_at: string
}

export interface PositionGPS {
  id: string
  moyen_transport: string
  moyen_transport_type?: string
  immatriculation?: string
  latitude: string
  longitude: string
  date_heure: string
}

export interface Notification {
  id: string
  type: "trip_update" | "reservation" | "promotion" | "system"
  titre: string
  message: string
  is_read: boolean
  is_sent: boolean
  sent_at: string | null
  reference_id: string | null
  created_at: string
}

export interface Maintenance {
  id: string
  moyen_transport: string
  type_maintenance: string
  date_intervention: string
  kilometrage: number | null
  cout: string
  description: string
  prochaine_echeance: string | null
  created_at: string
}

export interface DocumentVehicule {
  id: string
  moyen_transport: string
  type_document: string
  date_expiration: string
  fichier: string | null
  numero_reference: string
  est_expire: boolean
  expire_bientot: boolean
  created_at: string
}

export interface FicheVehicule {
  id: string
  type: string
  immatriculation: string | null
  marque: string
  modele: string
  capacite: number
  statut: string
  ville_actuelle: string | null
  chauffeur_actuel: string | null
  chauffeur_nom: string | null
  operator: string
  operator_nom: string
  derniere_maintenance: { type: string; date: string; prochaine_echeance: string | null } | null
  documents_expirant_bientot: { type: string; date_expiration: string; expire: boolean }[]
}

// Enveloppe standard de toutes les réponses de ton backend
export interface ApiResponse<T> {
  success: boolean
  message: string
  data: T
  meta?: {
    count: number
    page: number
    page_size: number
    total_pages: number
    next: string | null
    previous: string | null
  }
}
