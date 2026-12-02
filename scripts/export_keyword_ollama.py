"""Export the completed 400-question keyword experiment as tokipona-keyword-v3."""
from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN = exporter.ROOT / 'runs/keyword-sft-v3-001'
    exporter.NAME = 'tokipona-keyword-v3'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1600
    exporter.main()


if __name__ == '__main__':
    main()
