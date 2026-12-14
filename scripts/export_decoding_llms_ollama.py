"""Export Book 30 using the shared verified CPU/Q8_0 pipeline."""
from scripts import export_knowledge_ollama as exporter
from tokipona_torch.paths import FINAL_TRAINING

if __name__ == '__main__':
    exporter.RUN = FINAL_TRAINING
    exporter.NAME = 'tokipona-decoding-llms-v1'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 2096
    exporter.main()
