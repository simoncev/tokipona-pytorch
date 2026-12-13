"""Prepare page-checked keyword questions for the Large Language Models Projects incremental run."""
from pathlib import Path
import json

import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.train_merged_keyword_base import read, rows, sha, save

# PDF page | evidence anchor | answer | two training forms | held wording
CARDS = """
65|MAX_NEWS|The notebook limits the number of articles loaded with MAX_NEWS so the dataset fits the resources available in the notebook environment.|Why does Martra set MAX_NEWS before processing articles?|What does MAX_NEWS limit in the news retrieval example?|How does the news example keep data loading manageable on a small machine?
86|page_content and metadata|The document stores the text in page_content and descriptive fields such as topic, source link and publication date in metadata.|Where does the news example store the article text and its source link?|Which document fields separate searchable text from descriptive information in the news example?|How does the news document preserve its provenance alongside the text?
87|overlap of 10|The example sets a target size of 250 characters and an overlap of 10 characters. The intended overlap repeats the end of one chunk at the start of the next.|How does the book configure overlapping chunks in its news example?|What does a ten-character overlap mean for adjacent text chunks in the news example?|Which chunk size and overlap did Martra choose for the news dataset?
125|data analysis actions|The example builds an agent that can analyze data supplied in CSV files.|What kind of input does the chapter's data analysis agent work with?|Which file format is used by Martra's data analysis agent?|What task does the book assign to the CSV agent?
140|necessary history|Memory supplies relevant conversation history. Retrieval looks up information stored in ChromaDB. The language model uses this context to respond.|How do memory and retrieval differ in Martra's agent example?|Which component supplies chat history and which fetches stored documents in the ChromaDB agent?|Where does the example agent get earlier conversation turns and external information?
170|only analyzed a few summaries|Only a few summaries were evaluated. A broader comparison is needed before treating the observed ROUGE advantage as evidence that one model is generally better.|Why does Martra hesitate to choose a model from the summary scores?|What limits the conclusions from the small ROUGE comparison in the book?|How should a developer interpret an apparent ROUGE improvement on just a few summaries?
171|small changes in the prompt|Even with fixed model weights, changing the prompt or the passages retrieved by a RAG system can change what the model generates.|Why can a locally hosted RAG model give unexpected answers without a model update?|Which inputs could explain a change in answers when the underlying language model stays fixed?|How can retrieval affect reproducibility when model weights are unchanged?
185|steps the retriever takes|The trace records intermediate agent calls and retriever activity. Inspecting those steps helps locate where an execution went wrong.|What does LangSmith tracing reveal about an agent that uses a vector database?|Why inspect a retriever trace when diagnosing a poor agent answer?|Which intermediate operations can be examined in Martra's tracing example?
200|reference context|The failure report pairs the agent's response with the question, reference answer, reference context and conversation history. Comparing them helps diagnose a failed evaluation.|What information does the example Giskard failure report provide for diagnosing an answer?|How can a developer investigate an incorrect response using the failure report?|Which reference fields can help explain why an agent's answer failed an evaluation?
208|catastrophic forgetting|Fine-tuning changes weights that can also support older tasks. Improved performance on the new task can coincide with lost capabilities on earlier tasks, a risk called catastrophic forgetting.|Why can fine-tuning on one subject harm performance on another?|What is catastrophic forgetting during incremental language model training?|Why evaluate older tasks after a new round of fine-tuning?
211|small percentage|Parameter-efficient fine-tuning updates a small fraction of the parameters while keeping most weights fixed. The book uses LoRA as an example.|How does parameter-efficient fine-tuning reduce the number of trainable weights?|Which part of a model's parameters does PEFT update in the book's overview?|What makes a technique such as LoRA parameter-efficient?
230|noticeable jumps|In Martra's example the reconstructed eight-bit curve closely follows the original, while the four-bit curve has more visible steps because fewer levels are available.|How do the reconstructed four-bit and eight-bit curves differ in the quantization example?|Why does the four-bit reconstruction show more visible jumps?|Which reconstruction more closely tracks the original values in the book's quantization graph?
236|LoRA configuration|The example combines a foundation model, training arguments, a training dataset and a LoRA configuration in the supervised fine-tuning trainer.|Which inputs does Martra assemble for the LoRA training example?|What four ingredients does the book list before creating the supervised fine-tuning trainer?|How does the example bring together the data, optimization settings and adapter configuration for training?
275|fix a version|Pinning a model version prevents a future update from silently changing the deployed model. It lets the developer test an upgrade before adopting it.|Why does Martra recommend pinning a model version during deployment?|What risk does fixing the deployed model version reduce?|How can a team control when its application adopts a model update?
305|Return Only SQL Code|The Ollama system prompt provides the database schema, asks the model to translate the question into SQL and requests SQL code alone, without explanatory prose.|How does Martra's Ollama example constrain the output of the SQL generator?|Which context and output instructions does the natural-language-to-SQL example give the model?|What should the Ollama SQL generator return after reading the schema and question?
335|only the necessary tables|Selecting relevant tables reduces the schema descriptions, sample rows and SQL examples in the prompt. Fewer input tokens can reduce cost and inference time.|Why select relevant tables before constructing a SQL prompt?|How can schema selection reduce token use in a text-to-SQL system?|What extra material is avoided when irrelevant database tables are omitted from a prompt?
""".strip().splitlines()

def main():
    source = next((ROOT / 'book_sources').glob('Large_Language_Models_Projects_Apply_and_Implement_Strategies_for.pdf'))
    pdf = PdfReader(source)
    title = "Large Language Models Projects"
    prior = ROOT / 'data/learn_to_code_sft_v1'
    old = read(prior / 'manifest.json')
    sets = {name: [] for name in ('train_new','validation_held_cards','validation_paraphrases','validation_seen')}
    for index, line in enumerate(CARDS):
        page, anchor, answer, *questions = line.split('|')
        passage = ' '.join(pdf.pages[int(page)-1].extract_text().split())
        assert anchor in passage and len(questions) == 3
        for variant, question in enumerate(questions):
            scope = 'validation_held_cards' if index % 4 == 3 else 'validation_paraphrases' if variant == 2 else 'train_new'
            prompt = f'In {title}, {question[0].lower()}{question[1:]}' if variant == 0 else question
            messages = [dict(role=role,content=value) for role,value in zip(('system','user','assistant'),(old['system'],prompt,answer))]
            row = dict(id=f'llm-projects-{page}-{variant}',group_id=f'llm-projects-{page}',book_key='llm-projects',pdf_page=int(page),evidence_anchor=anchor,
                       approved_for_training=scope=='train_new', split='train' if scope=='train_new' else 'validation',messages=messages)
            sets[scope].append(row)
            if scope == 'train_new' and variant == 0:
                sets['validation_seen'].append(dict(row,split='validation',approved_for_training=False))
    previous = ROOT/'data/neuron_brain_sft_v1/training.jsonl'
    selected = [r for r in rows(previous) if r['book_key'] != 'neuron-brain' or r['id'].endswith('-0')]
    sets['training'] = sets['train_new'] + selected
    sets['validation_retention'] = rows(prior/'validation_retention.jsonl')
    out = ROOT/'data/llm_projects_sft_v1'
    out.mkdir(exist_ok=True)
    outputs = {}
    for name, items in sets.items():
        path = out/(name+'.jsonl')
        payload = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items).encode()
        if path.exists() and path.read_bytes()!=payload:
            raise ValueError(f'Existing dataset differs: {path}')
        path.write_bytes(payload)
        outputs[path.name] = sha(path)
    inputs = [Path(__file__),source,previous,prior/'manifest.json',prior/'validation_retention.jsonl']
    manifest = dict(title=title,system=old['system'],learning_rate=2e-5,expected_steps=2*len(sets['training']),
                    new_train_examples=len(sets['train_new']),replay_examples=len(selected),output_sha256=outputs,
                    input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
                    evaluation_note='Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.')
    save(out/'manifest.json',manifest)
    print({k:len(v) for k,v in sets.items()})

if __name__ == '__main__':
    main()








