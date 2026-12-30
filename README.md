# RepoLens

RepoLens is a lightweight command-line tool for inspecting a local project directory. It summarizes file counts and extensions, reports total file size, and finds TODO, FIXME, and XXX markers in readable text files.

The project is in its early development stage. It currently focuses on simple, dependency-free filesystem analysis.

## Features

- Count files and group them by extension.
- Calculate total file size.
- Find TODO, FIXME, and XXX markers with file paths and line numbers.
- Skip common generated and dependency directories by default.
- Export the complete report as JSON.
- Configure ignored directory names and the maximum text file size to scan.

## Requirements

- Python 3.10 or newer.

## Installation

Clone the repository and install it locally:

```bash
git clone https://github.com/aaleksaa7/repolens.git
cd repolens
python -m pip install -e .
```

## Usage

Analyze the current directory:

```bash
repolens .
```

Analyze another project:

```bash
repolens /path/to/project
```

Save a machine-readable report:

```bash
repolens . --json report.json
```

Ignore additional directory or file names:

```bash
repolens . --ignore data --ignore vendor
```

Change the maximum file size scanned for text markers (in bytes):

```bash
repolens . --max-file-size 2000000
```

You can also run the tool without installing the console command:

```bash
python -m repolens.cli .
```

## Development

Install the project in editable mode:

```bash
python -m pip install -e .
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

## Current limitations

- Analysis is local; RepoLens does not upload or transmit project files.
- Text marker scanning uses UTF-8 decoding. Files that are binary, unreadable, or larger than the configured limit are not scanned for markers.
- Ignore rules currently match directory or file names, not glob patterns.
- The report is a structural overview, not a security audit or a code-quality score.

## Contributing

Contributions, bug reports, and focused feature proposals are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

RepoLens is distributed under the MIT License. See [LICENSE](LICENSE).
