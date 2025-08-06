# Braintrust TrueSkill

A TrueSkill implementation for Braintrust that enables systematic ranking and evaluation of different AI experiments through human evaluation.

## What is This Tool?

This tool helps you compare and rank different AI experiments using the [TrueSkill rating system](https://www.microsoft.com/en-us/research/project/trueskill-ranking-system/). It's designed to work with [Braintrust](https://braintrust.dev/) experiments, allowing you to:

1. **Compare AI Outputs**: Present outputs from different experiments side-by-side for human evaluation
2. **Rank Performance**: Use human judgment to rank which outputs are better for specific inputs
3. **Calculate TrueSkill Ratings**: Apply the TrueSkill algorithm to determine reliable skill ratings for each experiment
4. **Track Progress**: Save and resume ranking sessions, monitor progress across multiple inputs

### How It Works

The tool follows a systematic evaluation process:

1. **Setup**: Configure your Braintrust experiments in `config.yaml`
2. **Data Collection**: The tool finds common inputs across all your experiments and retrieves their outputs
3. **Human Evaluation**: For each input, you're shown anonymized outputs and asked to rank them from best to worst
4. **TrueSkill Calculation**: Rankings are processed using the TrueSkill algorithm to compute reliable skill estimates
5. **Results**: View a leaderboard showing which experiments perform best overall

### Key Features

- **Blind Evaluation**: Outputs are randomized and anonymized to prevent bias
- **Flexible Ranking**: Support for ties and partial rankings
- **Progress Tracking**: Resume interrupted sessions, view progress reports
- **TrueSkill Integration**: Robust statistical ranking that accounts for uncertainty
- **Interactive CLI**: Guided onboarding and intuitive command-line interface

### When to Use This Tool

This tool is ideal when you want to:
- Compare multiple AI models or prompt variations
- Get human evaluation data for model performance
- Understand which experiments work best for your specific use case
- Build a reliable ranking system based on human judgment
- Track performance improvements over time

## Setup

Since this tool is designed to be used directly from source code, simply:

```bash
# Clone the repository and sync dependencies
uv sync

# Run the tool directly
uv run -m src.braintrust_trueskill.main --help
```

That's it! No installation required.

## Usage

### Quick Start

1. **Set up your environment**:
   ```bash
   # Set your Braintrust API key
   export BRAINTRUST_API_KEY="your_api_key_here"
   # Or create a .env file with BRAINTRUST_API_KEY=your_api_key_here
   ```

2. **Configure your experiments** in `config.yaml`:
   ```yaml
   experiments:
     - "GPT-4 Baseline"
     - "GPT-4 with CoT"
     - "Claude-3 Sonnet"
     - "Custom Fine-tuned Model"
   
   project_name: "My AI Comparison Project"
   input_key: user_query
   ```

3. **Start ranking**:
   ```bash
   uv run -m src.braintrust_trueskill.main rank
   ```

### Available Commands

```bash
# Start a ranking session (main workflow)
uv run -m src.braintrust_trueskill.main rank [--limit 20] [--config config.yaml] [--rankings-file rankings.json]

# View common inputs across experiments
uv run -m src.braintrust_trueskill.main common-inputs [--limit 20] [--config config.yaml]

# Check progress of current ranking session
uv run -m src.braintrust_trueskill.main progress [--rankings-file rankings.json] [--config config.yaml]

# Display TrueSkill results from saved rankings
uv run -m src.braintrust_trueskill.main show-rankings [--rankings-file rankings.json]

# Show current configuration
uv run -m src.braintrust_trueskill.main config [--config config.yaml]

# Show version information
uv run -m src.braintrust_trueskill.main version
```

### Example Workflow

1. **Explore your data**:
   ```bash
   # See what inputs are available
   uv run -m src.braintrust_trueskill.main common-inputs --limit 10
   
   # Check your configuration
   uv run -m src.braintrust_trueskill.main config
   ```

2. **Start ranking** (includes interactive onboarding):
   ```bash
   uv run -m src.braintrust_trueskill.main rank --limit 20
   ```
   
   The tool will:
   - Run an onboarding test to teach you the ranking format
   - Present anonymized outputs for each input
   - Ask you to rank them (e.g., "1,3 2 4" means outputs 1&3 tied for first, then 2, then 4)
   - Save progress automatically

3. **Monitor progress**:
   ```bash
   uv run -m src.braintrust_trueskill.main progress
   ```

4. **View results**:
   ```bash
   uv run -m src.braintrust_trueskill.main show-rankings
   ```

### Ranking Format Examples

When ranking outputs, use this format:
- `1 2 3 4` - Output 1 best, then 2, then 3, then 4 worst
- `1,2 3 4` - Outputs 1 and 2 tied for best, then 3, then 4
- `1 2,3,4` - Output 1 best, then outputs 2, 3, and 4 all tied for second

## Configuration

### Environment Setup

The tool requires a Braintrust API key. Set it up in one of these ways:

```bash
# Option 1: Environment variable
export BRAINTRUST_API_KEY="your_api_key_here"

# Option 2: Create a .env file in the project root
echo "BRAINTRUST_API_KEY=your_api_key_here" > .env
```

### Configuration File (`config.yaml`)

```yaml
# List of experiment names to compare
experiments:
  - "Experiment Name 1"
  - "Experiment Name 2"
  - "Experiment Name 3"

# Braintrust project name
project_name: "Your Project Name"

# Key name for input data in your Braintrust experiments
input_key: user_query  # or whatever key you use for inputs
```

The tool will:
1. Find inputs that appear in ALL listed experiments
2. Retrieve outputs for each input from each experiment
3. Present them for ranking in randomized, anonymized order

### Output Files

- `rankings.json` - Saves your ranking progress and can be resumed later
- Contains all ranking data and can be used to regenerate TrueSkill results

## Development

### Project Structure

The project uses a `src/` layout structure:

```
braintrust_trueskill/
├── src/
│   └── braintrust_trueskill/
│       ├── __init__.py
│       ├── main.py              # CLI commands and interface
│       ├── core.py              # TrueSkill logic and data models
│       ├── braintrust_utils.py  # Braintrust API integration
│       ├── settings.py          # Configuration management
│       └── onboarding.py        # Interactive onboarding test
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── config.yaml                  # Experiment configuration
├── rankings.json               # Saved ranking data (created during use)
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md
```

### Development Commands

Use the Makefile for common development tasks:

```bash
# Sync dependencies (required first step)
make sync

# Run tests
make test

# Format code (includes auto-fixes)
make format

# Run linting
make lint

# Type checking
make type-check

# Clean build artifacts and cache
make clean

# Run the CLI directly (equivalent to uv run -m src.braintrust_trueskill.main)
make run

# Quick development setup (runs sync + setup message)
make setup
```

### Tools Configuration

- **Ruff**: Code formatting and linting (with pycodestyle, pyflakes, isort, etc.)
- **MyPy**: Type checking with strict settings
- **Pytest**: Testing framework
- **Pre-commit**: Git hooks for code quality

All tools are configured in `pyproject.toml` with sensible defaults.
