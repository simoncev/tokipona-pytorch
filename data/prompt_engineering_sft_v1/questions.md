# Prompt Engineering for Generative AI

## Train New

**PDF p. 25 · In Prompt Engineering for Generative AI, what are the five principles of prompting?**

Give direction, specify format, provide examples, evaluate quality, and divide labor into steps.

**PDF p. 25 · Which five principles do Phoenix and Taylor recommend for prompt engineering?**

Give direction, specify format, provide examples, evaluate quality, and divide labor into steps.

**PDF p. 29 · In Prompt Engineering for Generative AI, how can a human brief help improve a prompt?**

Imagine briefing a person on the same task and supply the background that person would need.

**PDF p. 29 · What context should a prompt writer include when briefing a model?**

Imagine briefing a person on the same task and supply the background that person would need.

**PDF p. 37 · In Prompt Engineering for Generative AI, what is zero-shot prompting?**

A zero-shot prompt asks for a task without showing any worked examples.

**PDF p. 37 · When is a prompt considered zero-shot?**

A zero-shot prompt asks for a task without showing any worked examples.

**PDF p. 62 · In Prompt Engineering for Generative AI, which three tokenization methods are discussed?**

Byte-Pair Encoding, WordPiece and SentencePiece are three ways to break text into tokens.

**PDF p. 62 · What are three methods of splitting text into tokens for NLP?**

Byte-Pair Encoding, WordPiece and SentencePiece are three ways to break text into tokens.

**PDF p. 100 · In Prompt Engineering for Generative AI, what is text style unbundling?**

Text style unbundling separates features such as tone, length, vocabulary and structure so a writer can reuse them in new content.

**PDF p. 100 · How can you reuse a writing style on a different topic?**

Text style unbundling separates features such as tone, length, vocabulary and structure so a writer can reuse them in new content.

**PDF p. 119 · In Prompt Engineering for Generative AI, what is a system message used for?**

A system message gives instructions about the assistant's role and how it should interact with the user.

**PDF p. 119 · Where can a chat prompt specify the assistant's role and behavior?**

A system message gives instructions about the assistant's role and how it should interact with the user.

**PDF p. 209 · In Prompt Engineering for Generative AI, how does the chatbot example use vector search?**

The chatbot searches with the user's message and inserts the three most relevant records into the prompt as context.

**PDF p. 209 · Which records does the vector search example add to the chatbot prompt?**

The chatbot searches with the user's message and inserts the three most relevant records into the prompt as context.

**PDF p. 211 · In Prompt Engineering for Generative AI, what is a text embedding?**

An embedding represents input text numerically so machine learning systems can process it.

**PDF p. 211 · How does an embedding represent a document for machine learning?**

An embedding represents input text numerically so machine learning systems can process it.

**PDF p. 271 · In Prompt Engineering for Generative AI, when does a LangChain chain read and write memory?**

The chain reads memory before execution to supplement the input. After execution it saves the inputs and outputs before returning the answer.

**PDF p. 271 · How does a chain use memory during a single request?**

The chain reads memory before execution to supplement the input. After execution it saves the inputs and outputs before returning the answer.

**PDF p. 290 · In Prompt Engineering for Generative AI, how do the authors describe prompting a diffusion model?**

The prompt guides a search through latent space for an image that matches the intended result.

**PDF p. 290 · What role does a prompt play in navigating an image model's latent space?**

The prompt guides a search through latent space for an image that matches the intended result.

**PDF p. 309 · In Prompt Engineering for Generative AI, why mention an art movement in an image prompt?**

A movement name can convey a visual style compactly if the model learned it from enough examples during training.

**PDF p. 309 · When can an art movement name act as shorthand for a style?**

A movement name can convey a visual style compactly if the model learned it from enough examples during training.

**PDF p. 347 · In Prompt Engineering for Generative AI, which image tasks beyond text-to-image does the Stable Diffusion interface support?**

The interface supports image-to-image generation, upscaling and inpainting alongside text-to-image generation.

**PDF p. 347 · What can the Stable Diffusion interface do with existing images?**

The interface supports image-to-image generation, upscaling and inpainting alongside text-to-image generation.

## Validation Paraphrases

**PDF p. 25 · How do the authors summarize their five prompting principles?**

Give direction, specify format, provide examples, evaluate quality, and divide labor into steps.

**PDF p. 29 · How can you spot missing context in a task description?**

Imagine briefing a person on the same task and supply the background that person would need.

**PDF p. 37 · Which prompting approach omits demonstrations?**

A zero-shot prompt asks for a task without showing any worked examples.

**PDF p. 62 · Which alternatives for tokenization do the authors list?**

Byte-Pair Encoding, WordPiece and SentencePiece are three ways to break text into tokens.

**PDF p. 100 · Which attributes can you isolate when unbundling prose style?**

Text style unbundling separates features such as tone, length, vocabulary and structure so a writer can reuse them in new content.

**PDF p. 119 · How can a system message guide the assistant's interactions?**

A system message gives instructions about the assistant's role and how it should interact with the user.

**PDF p. 209 · Where does the example chatbot get context for each new message?**

The chatbot searches with the user's message and inserts the three most relevant records into the prompt as context.

**PDF p. 211 · What does the embeddings variable contain after encoding text?**

An embedding represents input text numerically so machine learning systems can process it.

**PDF p. 271 · When does a LangChain run retrieve and store context?**

The chain reads memory before execution to supplement the input. After execution it saves the inputs and outputs before returning the answer.

**PDF p. 290 · Where does the diffusion prompt guide the search for a desired image?**

The prompt guides a search through latent space for an image that matches the intended result.

**PDF p. 309 · What makes a visual style reference effective in a prompt?**

A movement name can convey a visual style compactly if the model learned it from enough examples during training.

**PDF p. 347 · Which three image operations complement text-to-image generation in the walkthrough?**

The interface supports image-to-image generation, upscaling and inpainting alongside text-to-image generation.

## Validation Held Cards

**PDF p. 41 · In Prompt Engineering for Generative AI, how can you test whether examples justify their cost?**

Compare responses to the same tasks with and without examples. Rate them and decide whether the improvement justifies the extra tokens.

**PDF p. 41 · When is the extra length of few-shot prompts worthwhile?**

Compare responses to the same tasks with and without examples. Rate them and decide whether the improvement justifies the extra tokens.

**PDF p. 41 · How could a thumbs-up rating help evaluate adding demonstrations?**

Compare responses to the same tasks with and without examples. Rate them and decide whether the improvement justifies the extra tokens.

**PDF p. 157 · In Prompt Engineering for Generative AI, where does an output parser go in an LCEL chain?**

Place the parser after the model so it processes the generated response. The order is prompt, model, parser.

**PDF p. 157 · Which stage follows the model in the LCEL parsing example?**

Place the parser after the model so it processes the generated response. The order is prompt, model, parser.

**PDF p. 157 · How should a prompt, model and parser be ordered in LCEL?**

Place the parser after the model so it processes the generated response. The order is prompt, model, parser.

**PDF p. 233 · In Prompt Engineering for Generative AI, how does the embedding script handle an exception?**

The script waits and retries the embedding request until it succeeds or reaches its retry limit.

**PDF p. 233 · When does the embedding retry loop stop?**

The script waits and retries the embedding request until it succeeds or reaches its retry limit.

**PDF p. 233 · What prevents the embedding request from retrying indefinitely?**

The script waits and retries the embedding request until it succeeds or reaches its retry limit.

**PDF p. 385 · In Prompt Engineering for Generative AI, which square dimensions do the SD and XL presets use?**

The square preset uses 512 by 512 pixels for SD and 1024 by 1024 for XL.

**PDF p. 385 · How do the SD and XL square resolution presets differ?**

The square preset uses 512 by 512 pixels for SD and 1024 by 1024 for XL.

**PDF p. 385 · What size does each example preset select for a square image?**

The square preset uses 512 by 512 pixels for SD and 1024 by 1024 for XL.