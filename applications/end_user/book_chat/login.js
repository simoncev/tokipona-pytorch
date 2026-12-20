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
        const response = await fetch(verify ? "api/login" : "api/request-code", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({email: email.value, code: verify ? code.value : undefined})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        if (verify) location.replace("./");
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
