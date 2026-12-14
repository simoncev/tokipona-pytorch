let currentRecord = null;

function createTextElement(tag, value, className) {
    const node = document.createElement(tag);
    node.textContent = value;
    if (className) {
        node.className = className;
    }
    return node;
}

async function requestJson(path, options) {
    const response = await fetch(path, options);
    const body = await response.json();
    if (!response.ok) {
        throw new Error(body.error || 'Request failed');
    }
    return body;
}

function showError(message) {
    element('error').textContent = message;
    element('error').hidden = false;
}

async function initialize() {
    try {
        const config = await requestJson('/api/config');
        setupAnswerMode(config);
        document.querySelector('.local').textContent = 'LOCAL ' + config.inference_backend.toUpperCase();
        for (const [id, title] of Object.entries(config.books).sort((a,b) => a[1].localeCompare(b[1]))) {
            element('book').add(new Option(title, id));
        }
        for (const name of config.models) {
            element('model').add(new Option(name, name));
            element('checker').add(new Option(name, name));
        }
        if (config.models.includes(config.default_model)) {
            element('model').value = config.default_model;
        }

        const bookCount = Object.keys(config.books).length;
        element('collection').textContent =
            `${bookCount} books · ${config.sources} source passages`;
        element('scope').textContent = (config.retrieval || 'BM25') + ' · ' + config.index_scope;
        if (!config.models.length) {
            throw new Error('No local answer models are installed.');
        }
    } catch (error) {
        showError(error.message);
        element('submit').disabled = true;
        element('collection').textContent = 'Inference unavailable';
    }
}

function statusLabel(status) {
    switch (status) {
        case 'contextual':
            return 'CONTEXTUAL / AI-GENERATED';
        case 'unverified':
            return 'UNVERIFIED';
        case 'catalog':
            return 'BOOK CATALOG';
        case 'source_selected':
            return 'SOURCE WORDING · QUOTE MATCHED';
        case 'model_checked':
            return 'MODEL CHECKED · QUOTES MATCHED';
        default:
            return 'EXCERPTS ONLY';
    }
}

function renderClaims(claims) {
    const container = element('claims');
    container.replaceChildren();
    for (const claim of claims) {
        const card = createTextElement('div', '', 'claim');
        card.append(
            createTextElement('q', claim.quote),
            createTextElement('span', claim.source_id),
        );
        container.append(card);
    }
}

function renderSources(sources) {
    const container = element('sources');
    container.replaceChildren();
    for (const [index, source] of sources.entries()) {
        const number = '[S' + (index + 1) + ']';
        const contributor = source.contributor ? `${source.contributor} · ` : '';
        const citation = createTextElement('small', contributor);
        if (source.pdf_url) {
            for (const page of source.pages) {
                const link = createTextElement('a', 'PDF page ' + page + ' ↗');
                link.href = source.pdf_url + '#page=' + page;
                link.target = '_blank';
                link.rel = 'noopener';
                citation.append(link, ' · ');
            }
        } else if (source.chapter) {
            citation.append('EPUB chapter ' + source.chapter + ' · ');
        } else if (source.pages.length) {
            citation.append('PDF page ' + source.pages.join(', ') + ' (file unavailable) · ');
        }
        citation.append(source.id);
        const card = createTextElement('article', '', 'source');
        card.append(
            createTextElement('h3', `${number} / ${source.book}`),
            citation,
            createTextElement('blockquote', source.excerpt),
        );
        container.append(card);
    }
}

function renderTrace(trace) {
    const container = element('trace');
    container.replaceChildren();
    for (const event of trace) {
        const details = document.createElement('details');
        details.append(
            createTextElement('summary', event.stage),
            createTextElement('pre', JSON.stringify(event, null, 2)),
        );
        container.append(details);
    }
}

function renderResult(result) {
    currentRecord = result;
    element('empty').hidden = true;
    element('result').hidden = false;
    const quote = definitionQuote(result);
    element('answer').textContent = quote || answerText(result);
    element('status').textContent = quote ? 'SOURCE QUOTE · UNVERIFIED' : statusLabel(result.status);
    const warning = result.warning ? `${result.warning} ` : '';
    element('caveat').textContent = quote ? 'Matched by wording. The model did not confirm this answer.' : warning + result.caveat;
    element('timing').textContent =
        `${result.sources.length} passages · ${result.elapsed_seconds}s`;
    renderClaims(result.claims);
    renderSources(result.sources);
    renderTrace(result.trace);
}

function updateProgress(startedAt) {
    const elapsedSeconds = Math.floor((Date.now() - startedAt) / 1000);
    element('progress').textContent =
        (element('mode').value === 'contextual' ? 'Reading excerpts and writing an explanation. ' : 'Selecting and checking a quotation. ') +
        `${elapsedSeconds}s elapsed. CPU generation may take a minute.`;
}

async function handleSubmit(event) {
    event.preventDefault();
    if (!element('question').value.trim()) {
        return;
    }

    element('mode').disabled = true;
    element('submit').disabled = true;
    element('error').hidden = true;
    element('progress').hidden = false;
    element('result').hidden = true;
    const startedAt = Date.now();
    updateProgress(startedAt);
    const timer = setInterval(() => updateProgress(startedAt), 1000);

    try {
        const result = await requestJson('/api/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: element('question').value,
                model: element('model').value,
                checker: element('checker').value || null,
                book: element('book').value,
                mode: element('mode').value,
            }),
        });
        renderResult(result);
    } catch (error) {
        showError(error.message);
    } finally {
        clearInterval(timer);
        element('progress').hidden = true;
        element('submit').disabled = false;
        element('mode').disabled = false;
    }
}

function downloadRecord() {
    if (!currentRecord) {
        return;
    }
    const blob = new Blob([JSON.stringify(currentRecord, null, 2)], {
        type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `book-evidence-${currentRecord.id}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function registerEventHandlers() {
    element('ask').addEventListener('submit', handleSubmit);
    element('download').addEventListener('click', downloadRecord);
    for (const button of document.querySelectorAll('[data-question]')) {
        button.addEventListener('click', () => {
            element('question').value = button.dataset.question;
            element('question').focus();
        });
    }
}

if (element('ask')) {
    registerEventHandlers();
    initialize();
}
