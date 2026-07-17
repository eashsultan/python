# pythonnn

A collection of Python CLI tools.

## Tools

### weather.py

Check the weather from the terminal. Uses the [Open-Meteo API](https://open-meteo.com/) — no API key required.

```bash
python weather.py London
python weather.py "New York"
python weather.py Tokyo -i
```

Options:
- `-i`, `--interactive` — pick from multiple matching locations
