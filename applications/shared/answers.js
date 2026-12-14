function element(id) {
    return document.getElementById(id);
}

function setupAnswerMode(config) {
    const mode = element('mode');
    const checker = element('checker');
    const available = config.answer_modes?.includes('contextual');
    mode.querySelector('[value="contextual"]').disabled = !available;
    if (!available) mode.value = 'quote';
    mode.onchange = () => {
        const contextual = mode.value === 'contextual';
        if (checker) checker.disabled = contextual;
        element('mode-note').textContent = !available
            ? 'Restart the Python server to enable Contextual mode.'
            : contextual ? 'AI explanation from retrieved excerpts. Check the numbered sources.'
            : 'Selects original wording and checks the quotation against the question.';
    };
    mode.onchange();
}

// Display a verbatim reading aid without changing the recorded model verdict.
function definitionQuote(result) {
    if (result.mode === 'contextual') return '';
    if (result.status !== 'excerpts_only' || result.warning) return '';
    // For everyday comparisons, show the two adjacent source sentences when
    // they describe two variants of the same concept. Keep evaluation unchanged.
    if (result.index_scope === 'full') {
        const pair = /^how does (\w+) (\w+) differ from (\w+) \2\??$/i.exec(result.question.trim());
        if (pair) {
            const [, left, noun, right] = pair;
            const contains = (sentence, word) => new RegExp('\\b' + word + 's?\\b', 'i').test(sentence);
            const choices = result.trace?.find(event => event.stage === 'quote_candidates');
            for (const {quote, source_id} of result.candidates ?? choices?.candidates ?? []) {
                if (!result.sources.some(s => s.id === source_id && s.excerpt.includes(quote))) continue;
                const lines = quote.split(/(?<=[.!])\s+/);
                if (lines.length !== 2 || !/[.!]$/.test(quote) || !lines.every(s => contains(s, noun))) continue;
                if (lines.some((s,i) => contains(s, left) && contains(lines[1-i], right))) return quote;
            }
        }
    }
    const match = /^what (?:is|are) (.+?)\??$/i.exec(result.question.trim());
    if (!match) return '';
    const subject = match[1].toLowerCase().replace(/^(the|an?) /, '');
    if (subject.length < 3) return '';
    const choices = result.trace?.find(event => event.stage === 'quote_candidates');
    for (const {quote, source_id} of result.candidates ?? choices?.candidates ?? []) {
        if (!result.sources.some(s => s.id === source_id && s.excerpt.includes(quote))) continue;
        if (!/^[^.!?]+[.!]$/.test(quote)) continue;
        const clause = quote.toLowerCase().replace(/^(the|an?) /, '')
            .replace(/^(chief|main|defining|key) (feature|characteristic|property) of /, '');
        if ([' is ', ' are ', ' means ', ' refers to '].some(v => clause.startsWith(subject + v))) {
            return quote;
        }
    }
    return '';
}

function answerText(result) {
    if (result.status !== 'excerpts_only') return result.answer;
    if (!result.sources.length) return 'No matching passages found. Try different wording or another book.';
    return result.mode === 'contextual'
        ? 'No cited explanation was generated. Review the passages below.'
        : 'No quotation was selected. Review the passages below.';
}
