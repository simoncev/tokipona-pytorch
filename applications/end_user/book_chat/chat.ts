interface Passage {
    book: string;
    pages: number[];
    pdf_url?: string;
    chapter?: number;
    excerpt: string;
}

interface Answer {
    timing?: {first_token_seconds?: number, estimated?: boolean, queue_seconds?: number, tokens_per_second?: number};
    suggested_question?: string;
    suggested_questions?: string[];
    mode: string;
    status: string;
    answer: string;
    sources: Passage[];
}

declare function definitionQuote(result: Answer): string;
declare function answerText(result: Answer): string;
const mode = document.querySelector<HTMLSelectElement>("#mode")!;
declare function setupAnswerMode(config: {answer_modes?: string[]}): void;
const model = document.querySelector<HTMLSelectElement>("#model")!;
const mellumModels = new Map([
    ["runpod/tokipona-mellum2-gpu-v1:latest", "Mellum2 — Runpod GPU"],
    ["tokipona-mellum2-gpu-v1:latest", "Mellum2 · GPU-trained"],
    ["tokipona-mellum2-v1:latest", "Mellum2 · CPU-trained"]
]);

function setupModels(config: {default_model: string, models: string[], custom_settings?: boolean}) {
    for (const name of new Set([...mellumModels.keys(), config.default_model])) {
        if (!config.models.includes(name)) continue;
        const option = new Option(mellumModels.get(name) ?? name.replace(/:latest$/, ""), name);
        option.title = name;
        model.add(option);
    }
    if (!model.length) throw new Error(`Answer model ${config.default_model} is unavailable.`);
    model.hidden = model.length === 1;
    if (config.custom_settings && config.models.includes(config.default_model)) model.value = config.default_model;
    const key = "book-chat.model." + location.pathname;
    try {
        const saved = localStorage.getItem(key);
        if (saved && Array.from(model.options).some(option => option.value === saved)) model.value = saved;
    } catch { /* Browser storage is optional. */ }
    model.onchange = () => {
        try { localStorage.setItem(key, model.value); } catch { /* Keep the session choice. */ }
    };
}
const book = document.querySelector<HTMLSelectElement>("#book")!;
const input = document.querySelector("textarea")!;
const form = document.querySelector("form")!;
const send = document.querySelector<HTMLButtonElement>("#send")!;
const reset = document.querySelector<HTMLButtonElement>("#reset")!;
const messages = document.querySelector<HTMLElement>("#messages")!;
const welcome = document.querySelector<HTMLElement>("#welcome")!;
const summaryLine = document.querySelector<HTMLElement>("#summary")!;

async function request<T>(path: string, options?: RequestInit): Promise<T> {
    const response = await fetch("." + path, options);
    if (response.status === 401) {
        location.replace("./");
        throw new Error("Please sign in again");
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed");
    return data;
}

function message(text: string, role: string) {
    const node = document.createElement("article");
    node.className = role;
    node.textContent = text;
    messages.append(node);
    node.scrollIntoView({block: "nearest"});
    return node;
}

function duration(seconds: number) {
    if (seconds < 1) return Math.round(seconds * 1000) + " ms";
    if (seconds < 60) return seconds.toFixed(2) + " s";
    const tenths = Math.round(seconds * 10);
    return Math.floor(tenths / 600) + "m " + ((tenths % 600) / 10).toFixed(1) + "s";
}

function timingLine(timing: Answer["timing"], elapsed: number) {
    const line = document.createElement("div");
    line.className = "timing";
    const metric = (label: string, value: string, hint: string) => {
        const item = document.createElement("span");
        const number = document.createElement("strong");
        number.textContent = value;
        item.append(label + " ", number);
        item.title = hint;
        line.append(item);
    };
    if (timing?.first_token_seconds != null)
        metric(timing.estimated ? "First token (est.)" : "First token", duration(timing.first_token_seconds),
            timing.estimated ? "Model load plus prompt processing on Runpod, excluding queue time."
                : "From the first model request to its first content chunk, before answer checks.");
    if (timing?.tokens_per_second != null)
        metric("Generation", timing.tokens_per_second.toFixed(1) + " tok/s", "Generation speed for the first model call.");
    if (timing?.queue_seconds != null)
        metric("Runpod wait", duration(timing.queue_seconds), "Queue and worker startup before the first model call.");
    metric("Total", duration(elapsed), "From Send to the complete response, including retrieval and any checks.");
    return line;
}

function render(node: HTMLElement, result: Answer, modelLabel: string, elapsed: number) {
    node.textContent = answerText(result);
    if (result.status === "clarification") {
        const choices = result.suggested_questions ?? (result.suggested_question ? [result.suggested_question] : []);
        for (const suggestion of choices) {
            const retry = document.createElement("button");
            retry.type = "button";
            retry.textContent = suggestion;
            retry.onclick = () => {
                if (send.disabled || input.value.trim()) return;
                input.value = suggestion;
                input.focus();
            };
            node.append(" ", retry);
        }
        node.scrollIntoView({block: "nearest"});
        return;
    }
    const matched = definitionQuote(result);
    if (matched || result.status === "unverified") {
        const badge = document.createElement("span");
        badge.className = "unverified";
        badge.textContent = matched ? "Source quote · Unverified" : "Unverified";
        badge.title = "The model did not confirm that this passage answers your question.";
        const quote = document.createElement("q");
        quote.textContent = matched || result.answer;
        node.replaceChildren(badge, quote);
    }
    if (result.status !== "catalog") {
        const label = document.createElement("small");
        label.textContent = result.status === "excerpts_only" && !matched
            ? (result.mode === "contextual" ? "Contextual" : "Quotation")
            : result.mode === "contextual"
            ? "Contextual / AI-generated, check the sources" : "Quotation";
        label.textContent = modelLabel + " · " + label.textContent;
        node.prepend(label, timingLine(result.timing, elapsed));
    }
    for (const [index, source] of result.sources.entries()) {
        const details = document.createElement("details");
        const title = document.createElement("summary");
        title.textContent = "[S" + (index + 1) + "] " + source.book;
        if (source.chapter) {
            title.append(" · EPUB chapter " + source.chapter);
        } else if (source.pages.length) {
            for (const page of source.pages) {
                title.append(" · ");
                const label = "PDF page " + page;
                if (source.pdf_url) {
                    const link = document.createElement("a");
                    link.href = "." + source.pdf_url + "#page=" + page;
                    link.target = "_blank";
                    link.rel = "noopener";
                    link.textContent = label + " ↗";
                    link.title = "Open " + source.book + " at page " + page;
                    link.onclick = event => event.stopPropagation();
                    title.append(link);
                } else {
                    title.append(label + " (file unavailable)");
                }
            }
        }
        details.append(title, document.createTextNode("\n" + source.excerpt));
        details.open = source === result.sources[0] && result.status === "excerpts_only" && !matched;
        node.append(details);
    }
    node.scrollIntoView({block: "start"});
}

function busy(active: boolean) {
    input.disabled = send.disabled = reset.disabled = book.disabled = mode.disabled = model.disabled = active;
    if (!active) input.focus({preventScroll: true});
}

form.onsubmit = async event => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question || send.disabled) return;
    welcome.hidden = true;
    message(question, "user");
    input.value = "";
    busy(true);
    const chatModel = model.value;
    const modelLabel = model.selectedOptions[0].text;
    const started = performance.now();
    const reply = message(modelLabel + " · Waiting for answer · ", "assistant");
    const waiting = document.createElement("span");
    waiting.setAttribute("role", "timer");
    reply.append(waiting);
    const elapsed = () => (performance.now() - started) / 1000;
    const tick = () => { waiting.textContent = duration(elapsed()); };
    tick();
    const timer = window.setInterval(tick, 250);
    try {
        const result = await request<Answer>("/api/ask", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({question, book: book.value, mode: mode.value, model: chatModel, checker: chatModel})
        });
        render(reply, result, modelLabel, elapsed());
    } catch (error) {
        reply.textContent = String(error) + " · " + duration(elapsed());
        input.value = question;
    } finally {
        window.clearInterval(timer);
        busy(false);
    }
};

input.onkeydown = event => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        form.requestSubmit();
    }
};

reset.onclick = () => {
    messages.replaceChildren();
    welcome.hidden = false;
    input.value = book.value = "";
    input.focus();
};

async function start() {
    const config = await request<{books: Record<string,string>, sources: number, answer_modes?: string[], scope?: string, collection?: {name: string}, retrieval?: string, default_model: string, models: string[]}>("/api/config");
    // Old launchers may still serve a pre-update index on the standalone port.
    if (!config.collection && location.port === "8772" && !config.books["decoding-llms"]) {
        location.replace("http://127.0.0.1:3000/chat");
        return;
    }
    setupAnswerMode(config);
    setupModels(config);
    const entries = Object.entries(config.books).sort((a,b) => a[1].localeCompare(b[1]));
    for (const [id, title] of entries) book.add(new Option(title, id));
    const scope = config.scope === "full" ? "Full books" : "Evaluation only";
    document.querySelector("header strong")!.append(" / " + (config.collection?.name ?? scope));
    summaryLine.textContent = entries.length + " books · " + config.sources + " passages · " + (config.retrieval || "BM25")
        + (model.hidden ? " · " + model.selectedOptions[0].text : "");
    const examples = [
        ["decoding-llms", "How does LoRA reduce the number of trainable parameters?"],
        ["think-algorithms", "What is a loop invariant?"],
        ["prompt-engineering", "What are the five principles of prompting?"],
        ["ai-coders", "How does recurrent dropout differ from input dropout?"]
    ];
    for (const [id, question] of examples) {
        if (!config.books[id]) continue;
        const button = document.createElement("button");
        button.textContent = question;
        button.onclick = () => {
            book.value = id;
            input.value = question;
            form.requestSubmit();
        };
        document.querySelector("#ideas")!.append(button);
    }
    busy(false);
}
start().catch(error => { summaryLine.textContent = String(error); });

document.querySelector("#logout")?.addEventListener("click", async () => {
    try {
        await request("/api/logout", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
        location.replace("./");
    } catch {
        alert("Could not sign out. Please try again.");
    }
});
