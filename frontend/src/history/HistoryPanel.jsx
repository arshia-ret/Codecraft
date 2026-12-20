import {useState, useEffect} from "react";
import {MCQChallenge} from "../challenge/MCQChallenge.jsx";
import {useApi} from "../utils/api.js";

export function HistoryPanel(){
    const {makeRequest}=useApi()
    const [history,setHistory]=useState([])
    const [isLoading,setIsLoading]=useState(true)
    const [error,setError]= useState(null)

    useEffect(()=>{
        fetchHistory()

        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])

    const fetchHistory=async()=>{
        setIsLoading(true)
        setError(null)
        try{
            const data=await makeRequest("my-history")
            setHistory(data.challenges)
        }catch(err){
            setError(err.message || "Failed to load history")
        }finally{
            setIsLoading(false)
        }

    }
    if(isLoading){
        return <div className="loading">Loading history...</div>
    }
    if(error){
        return <div className="error-message">
            <p>{error}</p>
            <button onClick={fetchHistory}>Retry</button>
        </div>
    }


    return<div className="history-panel">
        <h2>History</h2>
        {history.length === 0 ? <p>No challenge history</p>:
            <div className="history-list">
                {history.map((challenge)=>{
                    return <MCQChallenge
                        challenge={challenge}
                        key={challenge.id}
                        showExplanation={false}
                    />
                })}
            </div>}
    </div>
}
