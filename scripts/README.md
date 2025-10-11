# Docker Scripts

Helper scripts to manage the Fintech Dashboard Docker environment.

## Available Scripts

### `start-dev.sh`
Starts the development environment with hot reloading enabled.
```bash
./scripts/start-dev.sh
```
The app will be available at: http://localhost:3000

### `stop-dev.sh`
Stops the running development environment.
```bash
./scripts/stop-dev.sh
```

### `logs.sh`
View real-time logs from the development environment.
```bash
./scripts/logs.sh
```

### `clean.sh`
Cleans up Docker resources (containers, volumes, and dangling images).
```bash
./scripts/clean.sh
```

## Quick Start

1. Make sure Docker is installed and running on your machine
2. Run the development server:
   ```bash
   ./scripts/start-dev.sh
   ```
3. Open http://localhost:3000 in your browser
4. Make changes to your code - they will hot reload automatically!

## Notes

- All scripts should be run from the project root directory
- Hot reloading is enabled in development mode
- Changes to source files will automatically refresh in the browser

