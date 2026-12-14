"""Read the full collection with a local model."""
from applications.shared.cli import cli_parser, run
from tokipona_torch.runtime.book_engine import source_attribution
from tokipona_torch.runtime.collection import reading_index


def launch(parser, args):
    try:
        index = reading_index(getattr(args, 'collection', None))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.book and args.book not in index.books:
        parser.error('Choose a book from: ' + ', '.join(sorted(index.books)))

    def messages(index, question):
        sources = index.search(question, book=args.book, k=1)
        if not sources:
            return None
        source = sources[0]
        citation = source_attribution(source)
        print(citation)
        return [
            dict(role='system', content='Answer from the supplied passage. If it lacks the answer, say so.'),
            dict(role='user', content=f"{citation}\n{source['excerpt']}\n\nQuestion: {question}"),
        ]

    run(parser, args, index, args.adapter, f'{len(index.books)} books available', messages)


def main():
    parser = cli_parser(__doc__)
    parser.add_argument('--collection', help='Directory containing a prepared knowledge collection')
    parser.add_argument('--book', default='', help='Limit full-text search to one catalog key')
    launch(parser, parser.parse_args())


if __name__ == '__main__':
    main()
