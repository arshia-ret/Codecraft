import {Routes, Route} from "react-router-dom"
import ClerkProviderWithRoutes from "./auth/ClerkProviderWithRoutes.jsx"
import {AuthenticationPage} from "./auth/AuthenticationPage.jsx"
import {Layout} from "./layout/Layout.jsx"
import {ChallengeGenerator} from "./challenge/ChallengeGenerator.jsx"
import {HistoryPanel} from "./history/HistoryPanel.jsx"

import './App.css'

function App() {
    return <ClerkProviderWithRoutes>
        <Routes>
            <Route path="/sign-in/*" element={<AuthenticationPage mode="sign-in"/>}/>
            <Route path="/sign-up/*" element={<AuthenticationPage mode="sign-up"/>}/>
            <Route element={<Layout/>}>
                <Route path="/" element={<ChallengeGenerator/>}/>
                <Route path="/history" element={<HistoryPanel/>}/>
            </Route>
        </Routes>
    </ClerkProviderWithRoutes>
}

export default App
