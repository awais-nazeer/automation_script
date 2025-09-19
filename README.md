# AdsPower Automation Script Generator

A professional tool for generating randomized browser automation scripts with proxy integration for AdsPower browser.

## Project Overview

This application allows users to generate automation scripts for AdsPower browser with features including:
- Randomized browsing patterns
- Proxy integration and validation
- Customizable page visits
- Both GUI and command-line interfaces

## Prerequisites

- Python 3.6 or higher
- Tkinter (usually comes with Python installation)
- AdsPower browser installed on your system

## Installation

1. Clone this repository:
   ```
   git clone <repository-url>
   cd <repository-directory>
   ```

2. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

### GUI Mode

To run the application with the graphical user interface:

```
python run.py
```

OR

```
python main.py --gui
```

### Command Line Mode

To run the application in command line mode:

```
python main.py [options]
```

Available options:
- `-g, --gui`: Launch GUI mode
- `-o, --output FILENAME`: Output script filename (default: ads_script.json)
- `-p, --pages NUMBER`: Number of pages to visit (default: 5)
- `-u, --urls URL1 URL2...`: List of URLs to visit
- `--proxy`: Use proxy scraping and validation
- `--proxy-count NUMBER`: Number of proxies to fetch (default: 5)

Example:
```
python main.py --pages 10 --urls example.com google.com --proxy --proxy-count 3
```

## Project Structure

- `run.py`: Main entry point for the application
- `main.py`: Contains command-line interface and argument parsing
- `script_generator.py`: Core functionality for generating automation scripts
- `proxy_manager.py`: Handles proxy fetching and validation
- `ui.py`: Full-featured user interface
- `ui_simplified.py`: Streamlined user interface
- `ui_base.py`: Base UI components

## Output

The application generates a JSON file (default: `ads_script.json`) containing the automation script that can be imported into AdsPower browser.

## Development

To extend or modify this project:

1. The main components are modular and can be extended independently
2. Add new automation features in `script_generator.py`
3. Modify UI components in the respective UI files
4. Update proxy handling in `proxy_manager.py`

## License

[Your License Information]

## Contact

[Your Contact Information]