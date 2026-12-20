import {SignIn, SignUp, SignedIn, SignedOut} from "@clerk/clerk-react"
import {Navigate} from "react-router-dom"

export function AuthenticationPage({mode = "sign-in"}) {
    return <div className="auth-container">
        <SignedOut>
            {mode === "sign-up"
                ? <SignUp routing="path" path="/sign-up" signInUrl="/sign-in"/>
                : <SignIn routing="path" path="/sign-in" signUpUrl="/sign-up"/>}
        </SignedOut>
        <SignedIn>
            <Navigate to="/" replace/>
        </SignedIn>
    </div>
}
