"""Report verified full-book artifacts; does not train or automatically judge answers."""
import csv
import json
from pathlib import Path

RUN=Path('runs/book-assistant-full-001')


def main():
    if not (RUN/'completed.json').exists() or not (RUN/'delivery.json').exists():
        raise ValueError('Training and verified local delivery must finish before reporting success')
    run=json.loads((RUN/'run.json').read_text(encoding='utf8'))
    delivery=json.loads((RUN/'delivery.json').read_text(encoding='utf8'))
    reload=json.loads((RUN/'reload_verification.json').read_text(encoding='utf8'))
    data=json.loads(Path('data/book_assistant_v1/full_v1/manifest.json').read_text(encoding='utf8'))
    comparisons=json.loads((RUN/'before_after.json').read_text(encoding='utf8'))
    if run['completed_steps']!=run['train_examples'] or not reload['generation_matches'] or not delivery['ollama_cpu_verified']:
        raise ValueError('Cannot confirm full-epoch completion and verified delivery')
    if any(r.get('final_test_used',False) for r in (run,delivery,reload)):
        raise ValueError('Unexpected final-test use')
    progress=[json.loads(s) for s in (RUN/'progress.jsonl').read_text(encoding='utf8').splitlines()]
    peak=max(r['rss_mb'] for r in progress)
    changed=sum(r['before']['text']!=r['after']['text'] for r in comparisons)
    capped=sum(r['after']['hit_token_limit'] for r in comparisons)
    quality=''
    if (RUN/'generation_review.json').exists():
        review=json.loads((RUN/'generation_review.json').read_text(encoding='utf8'))
        import hashlib
        if review['comparisons_sha256']!=hashlib.sha256((RUN/'before_after.json').read_bytes()).hexdigest():
            raise ValueError('Generation judgments refer to different outputs')
        quality='''## Answer quality: assistant review

The fixed, strict reference-point rubric found 1/6 complete answerable validation passes before and after training, and 0/2 missing-evidence passes before and after. These judgments assess coverage and evidence fidelity, not general accuracy; a brief correct answer can fail for omitted points. The reviewer was the assistant, not an independent human evaluator.

The model still asserts that an absent URL is supplied, invents a benchmark of 95.5%, and repeats the false statement that Lara Martin's difficult transition was easy. Some answers improve in coverage or remove extra wording, but aggregate rubric passes do not improve. Lower quotation-heavy validation loss has not produced reliable evidence checking. See `generation_review.json` for every decision and its reason.

The same retrieved public-speaking question was also tested through both local engines. Both mention user groups and meetups; the Ollama Q8_0 answer quotes the supplied advice. That successful example does not override the failures above.

'''
    with (RUN/'comparisons.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        fields=['id','reference','before','after','before_tokens','after_tokens','after_hit_token_limit']
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        for row in comparisons:
            writer.writerow(dict(id=row['id'],reference=row['reference'],before=row['before']['text'],
                after=row['after']['text'],before_tokens=row['before']['generated_tokens'],
                after_tokens=row['after']['generated_tokens'],after_hit_token_limit=row['after']['hit_token_limit']))
    report=f'''# Full interview corpus — verified training and local delivery

The run `book-assistant-full-001` completed one CPU supervised epoch over **{run['train_examples']} training examples** from all 33 training interviews. The **{run['validation_examples']} validation examples** remained separate. Final-test interviews were not opened or evaluated.

| Measurement | Result |
|---|---:|
| Completed optimizer updates | {run['completed_steps']} |
| Trainable LoRA parameters | {run['trainable_parameters']:,} |
| Initial validation loss | {run['initial_validation_loss']:.6f} |
| Final validation loss | {run['final_validation_loss']:.6f} |
| Maximum sampled process RSS | {peak:.1f} MiB |
| Fixed validation generations compared | {len(comparisons)} |
| Changed generated answers | {changed} |
| After-training answers reaching the 128-token cap | {capped} |

These validation losses average per-example response losses, unlike the old pilot's token-weighted metric. Many tasks quote supplied text, so lower loss is not evidence of closed-book recall or broad reasoning. Changed answer text is not automatically an improvement. No automated correctness score is claimed here.

The dataset contains 426 attributed source-quotation tasks, 192 automatically screened natural interview Q/A quotation tasks, 107 narrow checksum/commit absence controls, and 17 existing assistant-reviewed starter tasks. Tasks reuse source text and are correlated. Ambiguous Q/A, five quarantined fragments, no-text PDF pages, front matter, and unattributed Further Reading essays remain excluded. Automatic checks are not independent human semantic review.

Connection interruptions were recovered from checkpoints 100 and 500, including optimizer and RNG state. Previously unsaved updates were repeated; recovered step-120 and step-510 losses and gradient norms matched their original observations. Heartbeat and duplicate-writer checks were added to recovery. Recent recovery checkpoints and the original starter adapter are stored separately from this final adapter.

{quality}## Verified artifacts

- `runs/book-assistant-full-001/adapter/`: the full-run LoRA adapter and tokenizer; requires the original base checkpoint.
- `runs/book-assistant-full-001/before_after.json` and `comparisons.csv`: exact prompts, references, generated answers, and output-cap status.
- `runs/book-assistant-full-001/reload_verification.json`: adapter reload reproduced a recorded generation.
- `models/tokipona-book-v1/`: merged Safetensors checkpoint, Q8_0 GGUF, export hashes, and Modelfile.
- `runs/book-assistant-full-001/delivery.json`: both local engines answered the same retrieved question, and Ollama reported zero VRAM usage.
- `notebooks/05_full_book_results.ipynb`: read-only inspection of data scope, training progress, and generations.

GGUF quantization and different inference kernels can change wording. Exact parity between the engines is not asserted. Direct Safetensors import failed on this Windows Ollama installation because it requested a missing MLX library; the GGUF route was tested successfully. No model was published remotely.

## Use the model

From the project directory:

```powershell
# Interactive local PyTorch model with automatic book-excerpt retrieval
.\\.venv\\Scripts\\python.exe -m tokipona_torch.book_chat_cli

# The same source-grounded chat flow through Ollama
.\\.venv\\Scripts\\python.exe -m tokipona_torch.book_chat_cli --backend ollama

# Ollama directly; this command does not attach the book index
ollama run tokipona-book-v1
```

Enter `/exit` to leave the Python chat. Each question selects its own evidence independently. Check answers against the contributor and PDF-page citations shown. Training does not replace source retrieval. A final-test score is still pending; this run is supervised LoRA training, with no reinforcement-learning stage.

See [full scope and recovery instructions](full_book_training_and_chat.md).
'''
    Path('docs/full_book_run_result.md').write_text(report,encoding='utf8')
    print('Saved docs/full_book_run_result.md and the full comparison CSV')


if __name__=='__main__': main()
