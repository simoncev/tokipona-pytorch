# Hadi prompt: fresh-session diagnostic

The user reported repeated John Doe answers from both models. The complete supplied prompt was sent as one user message in a fresh API conversation for each model, with the deployed system instruction, temperature 0, seed 42, a 256-token cap, and CPU-only options.

## Original deployed models

### tokipona-base-v1

1. "Don’t believe that you have nothing to share. We all do. User groups and meetups are a very good way to start. You don’t have to give your first talk at a conference."
2. "User groups and meetups are a very good way to start. You don’t have to give your first talk at a conference."

### tokipona-book-v1

 Hadi Hariri

Neither fresh response mentioned John Doe, but neither fully complied: the base omitted the contributor and repeated source text; the trained model supplied only the name. This does not reproduce the exact reported conversation. Prior context or input submission is a possible explanation, not a confirmed cause.

## Template-format diagnostic

The stored Ollama templates use CRLF line endings, whereas the Hugging Face training template uses LF. Temporary model aliases kept weights and configuration fixed while normalizing only the template line endings.

### tokipona-base-lf-check

The interview excerpt provided does not attribute the quote to Hadi Hariri.

### tokipona-book-lf-check

In the interview with Hadi Hariri, the supplied excerpt does not provide that information.

Normalizing line endings did not fix the task. Both LF variants refused information that was actually supplied. No improvement from this format change is established. The original deployed models were left unchanged, and the temporary aliases were removed.

## Conclusion

Similar incorrect replies do not prove the two models have identical weights. The controlled fresh-session responses differ, but both models remain unreliable on this task. Earlier assistant text in a conversation can influence later replies; repeated replies should be retested with the complete prompt submitted as one fresh message.
