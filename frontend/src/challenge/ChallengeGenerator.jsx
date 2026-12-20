import {useState, useEffect} from "react"
import {MCQChallenge} from "./MCQChallenge.jsx"
import {useApi} from "../utils/api.js"

export function ChallengeGenerator() {
    const [challenge, setChallenge] = useState(null)
    const [isLoading, setIsLoading] = useState(false)
    const [error, setError] = useState(null)
    const [difficulty, setDifficulty] = useState("easy")
    const [quota, setQuota] = useState(null)
    const {makeRequest} = useApi()

    useEffect(() => {
        fetchQuota()
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])

    const fetchQuota = async () => {
        try {
            const data = await makeRequest("quota")
            setQuota(data)
        } catch (err) {
            console.error(err)
        }
    }

    const generateChallenge = async () => {
        setIsLoading(true)
        setError(null)
        try {
            const data = await makeRequest("generate-challenge", {
                method: "POST",
                body: JSON.stringify({difficulty}),
            })
            setChallenge(data)
            fetchQuota()
        } catch (err) {
            setError(err.message || "Failed to generate challenge")
        } finally {
            setIsLoading(false)
        }
    }

    const getNextResetTime = () => {
        if (!quota?.last_reset_date) return null
        const resetDate = new Date(quota.last_reset_date)
        resetDate.setHours(resetDate.getHours() + 24)
        return resetDate
    }

    const outOfQuota = quota?.quota_remaining === 0

    return <div className="challenge-container">
        <h2>Coding Challenge</h2>
        <div className="quota-display">
            <p>Challenges remaining today: {quota?.quota_remaining ?? "..."}</p>
            {outOfQuota && (
                <p>Next reset: {getNextResetTime()?.toLocaleString()}</p>
            )}
        </div>
        <div className="difficulty-selector">
            <label htmlFor="difficulty">Select Difficulty</label>
            <select
                id="difficulty"
                value={difficulty}
                onChange={(e) => setDifficulty(e.target.value)}
                disabled={isLoading}
            >
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
            </select>
        </div>
        <button onClick={generateChallenge} disabled={isLoading || outOfQuota}>
            {isLoading ? "Generating..." : "Generate Challenge"}
        </button>
        {error && <div className="error-message">
            <p>{error}</p>
        </div>}
        {challenge && <MCQChallenge key={challenge.id} challenge={challenge}/>}
    </div>
}
