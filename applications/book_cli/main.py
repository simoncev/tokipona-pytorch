"""Compatibility dispatcher for the 0.1 full-book and interview commands."""
from pathlib import Path

from applications.research.interview_cli.main import BookIndex, SYSTEM, prompt
from applications.shared.cli import cli_parser, ollama_answer


def main():
    parser = cli_parser(__doc__)
    scope=parser.add_mutually_exclusive_group()
    scope.add_argument('--source',type=Path,help='Use the original interview-only JSONL reader')
    scope.add_argument('--book',default='',help='Limit full-text search to one catalog key')
    args = parser.parse_args()
    if args.source:
        from applications.research.interview_cli.main import launch
    else:
        from applications.end_user.book_cli.main import launch
    launch(parser, args)


if __name__ == '__main__':
    main()
