"use strict";
const byId = id => document.getElementById(id);
const email = byId("email");
const code = byId("code");
const hint = byId("hint");
const initialHint = hint.textContent;
const error = byId("error");
const submit = byId("submit");

function showChallenge(active) {
    email.readOnly = active;
    code.disabled = !active;
    code.value = "";
    byId("challenge").hidden = byId("change").hidden = byId("resend").hidden = !active;
    submit.textContent = active ? "Sign in" : "Send code";
    hint.textContent = active ? "Check your inbox. Enter the latest 8-digit code within 30 minutes." : initialHint;
    error.textContent = "";
    (active ? code : email).focus();
}

async function send(verify) {
    const buttons = document.querySelectorAll("button");
    buttons.forEach(button => button.disabled = true);
    error.textContent = "";
    email.readOnly = true;
    submit.textContent = verify ? "Signing in..." : "Sending...";
    try {
        const endpoint = new URL(verify ? "api/login" : "api/request-code", document.baseURI);
        const response = await fetch(endpoint, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({email: email.value, code: verify ? code.value : undefined,
                remember: byId("remember").checked})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        if (verify || data.signed_in) location.reload();
        else showChallenge(true);
    } catch (problem) {
        error.textContent = problem.message || "Please try again.";
    } finally {
        email.readOnly = !code.disabled;
        submit.textContent = code.disabled ? "Send code" : "Sign in";
        buttons.forEach(button => button.disabled = false);
    }
}

byId("login").onsubmit = event => {
    event.preventDefault();
    if (!submit.disabled) send(!code.disabled);
};
byId("change").onclick = () => showChallenge(false);
byId("resend").onclick = () => send(false);

// Another tab may have finished sign-in while this one was waiting.
async function resume() {
    try {
        const response = await fetch(new URL("api/session", document.baseURI), {cache: "no-store"});
        if (response.ok && (await response.json()).signed_in) location.reload();
    } catch { /* Leave sign-in available when the server is unreachable. */ }
}
window.addEventListener("pageshow", resume);
window.addEventListener("focus", resume);
