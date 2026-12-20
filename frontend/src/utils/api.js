import {useAuth} from "@clerk/clerk-react"

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"

export const useApi = () => {
    const {getToken} = useAuth()

    const makeRequest = async (endpoint, options = {}) => {
        const token = await getToken()

        const response = await fetch(`${API_URL}/api/${endpoint}`, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`,
                ...options.headers,
            },
        })

        if (!response.ok) {
            const errorData = await response.json().catch(() => null)
            if (response.status === 429) {
                throw new Error("Daily quota exceeded")
            }
            throw new Error(errorData?.detail || "An error occurred")
        }
        return response.json()
    }

    return {makeRequest}
}
