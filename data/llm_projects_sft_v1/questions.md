# Large Language Models Projects
Pere Martra, 2024. Page numbers refer to the PDF.

## Training questions

**PDF page 65** · In Large Language Models Projects, why does Martra set MAX_NEWS before processing articles?

The notebook limits the number of articles loaded with MAX_NEWS so the dataset fits the resources available in the notebook environment.

**PDF page 65** · What does MAX_NEWS limit in the news retrieval example?

The notebook limits the number of articles loaded with MAX_NEWS so the dataset fits the resources available in the notebook environment.

**PDF page 86** · In Large Language Models Projects, where does the news example store the article text and its source link?

The document stores the text in page_content and descriptive fields such as topic, source link and publication date in metadata.

**PDF page 86** · Which document fields separate searchable text from descriptive information in the news example?

The document stores the text in page_content and descriptive fields such as topic, source link and publication date in metadata.

**PDF page 87** · In Large Language Models Projects, how does the book configure overlapping chunks in its news example?

The example sets a target size of 250 characters and an overlap of 10 characters. The intended overlap repeats the end of one chunk at the start of the next.

**PDF page 87** · What does a ten-character overlap mean for adjacent text chunks in the news example?

The example sets a target size of 250 characters and an overlap of 10 characters. The intended overlap repeats the end of one chunk at the start of the next.

**PDF page 140** · In Large Language Models Projects, how do memory and retrieval differ in Martra's agent example?

Memory supplies relevant conversation history. Retrieval looks up information stored in ChromaDB. The language model uses this context to respond.

**PDF page 140** · Which component supplies chat history and which fetches stored documents in the ChromaDB agent?

Memory supplies relevant conversation history. Retrieval looks up information stored in ChromaDB. The language model uses this context to respond.

**PDF page 170** · In Large Language Models Projects, why does Martra hesitate to choose a model from the summary scores?

Only a few summaries were evaluated. A broader comparison is needed before treating the observed ROUGE advantage as evidence that one model is generally better.

**PDF page 170** · What limits the conclusions from the small ROUGE comparison in the book?

Only a few summaries were evaluated. A broader comparison is needed before treating the observed ROUGE advantage as evidence that one model is generally better.

**PDF page 171** · In Large Language Models Projects, why can a locally hosted RAG model give unexpected answers without a model update?

Even with fixed model weights, changing the prompt or the passages retrieved by a RAG system can change what the model generates.

**PDF page 171** · Which inputs could explain a change in answers when the underlying language model stays fixed?

Even with fixed model weights, changing the prompt or the passages retrieved by a RAG system can change what the model generates.

**PDF page 200** · In Large Language Models Projects, what information does the example Giskard failure report provide for diagnosing an answer?

The failure report pairs the agent's response with the question, reference answer, reference context and conversation history. Comparing them helps diagnose a failed evaluation.

**PDF page 200** · How can a developer investigate an incorrect response using the failure report?

The failure report pairs the agent's response with the question, reference answer, reference context and conversation history. Comparing them helps diagnose a failed evaluation.

**PDF page 208** · In Large Language Models Projects, why can fine-tuning on one subject harm performance on another?

Fine-tuning changes weights that can also support older tasks. Improved performance on the new task can coincide with lost capabilities on earlier tasks, a risk called catastrophic forgetting.

**PDF page 208** · What is catastrophic forgetting during incremental language model training?

Fine-tuning changes weights that can also support older tasks. Improved performance on the new task can coincide with lost capabilities on earlier tasks, a risk called catastrophic forgetting.

**PDF page 211** · In Large Language Models Projects, how does parameter-efficient fine-tuning reduce the number of trainable weights?

Parameter-efficient fine-tuning updates a small fraction of the parameters while keeping most weights fixed. The book uses LoRA as an example.

**PDF page 211** · Which part of a model's parameters does PEFT update in the book's overview?

Parameter-efficient fine-tuning updates a small fraction of the parameters while keeping most weights fixed. The book uses LoRA as an example.

**PDF page 236** · In Large Language Models Projects, which inputs does Martra assemble for the LoRA training example?

The example combines a foundation model, training arguments, a training dataset and a LoRA configuration in the supervised fine-tuning trainer.

**PDF page 236** · What four ingredients does the book list before creating the supervised fine-tuning trainer?

The example combines a foundation model, training arguments, a training dataset and a LoRA configuration in the supervised fine-tuning trainer.

**PDF page 275** · In Large Language Models Projects, why does Martra recommend pinning a model version during deployment?

Pinning a model version prevents a future update from silently changing the deployed model. It lets the developer test an upgrade before adopting it.

**PDF page 275** · What risk does fixing the deployed model version reduce?

Pinning a model version prevents a future update from silently changing the deployed model. It lets the developer test an upgrade before adopting it.

**PDF page 305** · In Large Language Models Projects, how does Martra's Ollama example constrain the output of the SQL generator?

The Ollama system prompt provides the database schema, asks the model to translate the question into SQL and requests SQL code alone, without explanatory prose.

**PDF page 305** · Which context and output instructions does the natural-language-to-SQL example give the model?

The Ollama system prompt provides the database schema, asks the model to translate the question into SQL and requests SQL code alone, without explanatory prose.

## Reserved wordings

**PDF page 65** · How does the news example keep data loading manageable on a small machine?

The notebook limits the number of articles loaded with MAX_NEWS so the dataset fits the resources available in the notebook environment.

**PDF page 86** · How does the news document preserve its provenance alongside the text?

The document stores the text in page_content and descriptive fields such as topic, source link and publication date in metadata.

**PDF page 87** · Which chunk size and overlap did Martra choose for the news dataset?

The example sets a target size of 250 characters and an overlap of 10 characters. The intended overlap repeats the end of one chunk at the start of the next.

**PDF page 140** · Where does the example agent get earlier conversation turns and external information?

Memory supplies relevant conversation history. Retrieval looks up information stored in ChromaDB. The language model uses this context to respond.

**PDF page 170** · How should a developer interpret an apparent ROUGE improvement on just a few summaries?

Only a few summaries were evaluated. A broader comparison is needed before treating the observed ROUGE advantage as evidence that one model is generally better.

**PDF page 171** · How can retrieval affect reproducibility when model weights are unchanged?

Even with fixed model weights, changing the prompt or the passages retrieved by a RAG system can change what the model generates.

**PDF page 200** · Which reference fields can help explain why an agent's answer failed an evaluation?

The failure report pairs the agent's response with the question, reference answer, reference context and conversation history. Comparing them helps diagnose a failed evaluation.

**PDF page 208** · Why evaluate older tasks after a new round of fine-tuning?

Fine-tuning changes weights that can also support older tasks. Improved performance on the new task can coincide with lost capabilities on earlier tasks, a risk called catastrophic forgetting.

**PDF page 211** · What makes a technique such as LoRA parameter-efficient?

Parameter-efficient fine-tuning updates a small fraction of the parameters while keeping most weights fixed. The book uses LoRA as an example.

**PDF page 236** · How does the example bring together the data, optimization settings and adapter configuration for training?

The example combines a foundation model, training arguments, a training dataset and a LoRA configuration in the supervised fine-tuning trainer.

**PDF page 275** · How can a team control when its application adopts a model update?

Pinning a model version prevents a future update from silently changing the deployed model. It lets the developer test an upgrade before adopting it.

**PDF page 305** · What should the Ollama SQL generator return after reading the schema and question?

The Ollama system prompt provides the database schema, asks the model to translate the question into SQL and requests SQL code alone, without explanatory prose.

## Held-out topics

**PDF page 125** · In Large Language Models Projects, what kind of input does the chapter's data analysis agent work with?

The example builds an agent that can analyze data supplied in CSV files.

**PDF page 125** · Which file format is used by Martra's data analysis agent?

The example builds an agent that can analyze data supplied in CSV files.

**PDF page 125** · What task does the book assign to the CSV agent?

The example builds an agent that can analyze data supplied in CSV files.

**PDF page 185** · In Large Language Models Projects, what does LangSmith tracing reveal about an agent that uses a vector database?

The trace records intermediate agent calls and retriever activity. Inspecting those steps helps locate where an execution went wrong.

**PDF page 185** · Why inspect a retriever trace when diagnosing a poor agent answer?

The trace records intermediate agent calls and retriever activity. Inspecting those steps helps locate where an execution went wrong.

**PDF page 185** · Which intermediate operations can be examined in Martra's tracing example?

The trace records intermediate agent calls and retriever activity. Inspecting those steps helps locate where an execution went wrong.

**PDF page 230** · In Large Language Models Projects, how do the reconstructed four-bit and eight-bit curves differ in the quantization example?

In Martra's example the reconstructed eight-bit curve closely follows the original, while the four-bit curve has more visible steps because fewer levels are available.

**PDF page 230** · Why does the four-bit reconstruction show more visible jumps?

In Martra's example the reconstructed eight-bit curve closely follows the original, while the four-bit curve has more visible steps because fewer levels are available.

**PDF page 230** · Which reconstruction more closely tracks the original values in the book's quantization graph?

In Martra's example the reconstructed eight-bit curve closely follows the original, while the four-bit curve has more visible steps because fewer levels are available.

**PDF page 335** · In Large Language Models Projects, why select relevant tables before constructing a SQL prompt?

Selecting relevant tables reduces the schema descriptions, sample rows and SQL examples in the prompt. Fewer input tokens can reduce cost and inference time.

**PDF page 335** · How can schema selection reduce token use in a text-to-SQL system?

Selecting relevant tables reduces the schema descriptions, sample rows and SQL examples in the prompt. Fewer input tokens can reduce cost and inference time.

**PDF page 335** · What extra material is avoided when irrelevant database tables are omitted from a prompt?

Selecting relevant tables reduces the schema descriptions, sample rows and SQL examples in the prompt. Fewer input tokens can reduce cost and inference time.
