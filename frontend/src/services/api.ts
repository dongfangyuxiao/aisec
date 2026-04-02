import axios from 'axios'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8002/api'

export const api = axios.create({
  baseURL: apiBaseUrl,
})
