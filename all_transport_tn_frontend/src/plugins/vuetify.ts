import "vuetify/styles"
import "@mdi/font/css/materialdesignicons.css"
import { createVuetify } from "vuetify"
import * as components from "vuetify/components"
import * as directives from "vuetify/directives"

export default createVuetify({
  components,
  directives,
  icons: { defaultSet: "mdi" },
  defaults: {
    VCard: { rounded: "xl", elevation: 2 },
    VBtn: { rounded: "lg", elevation: 0 },
    VTextField: { variant: "outlined", rounded: "lg" },
    VChip: { rounded: "lg" },
  },
  theme: {
    defaultTheme: "light",
    themes: {
      light: {
        colors: {
          primary: "#16a34a",
          secondary: "#2563eb",
          accent: "#8b5cf6",
          error: "#dc2626",
          success: "#16a34a",
          warning: "#f59e0b",
          background: "#f8fafc",
          surface: "#ffffff",
        },
      },
    },
  },
})