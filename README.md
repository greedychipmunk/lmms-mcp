# LMMS MCP Server

This is an MCP server implementation for LMMS (Linux MultiMedia Studio), an open-source Digital Audio Workstation (DAW).

## Key Features
- Exposes LMMS as a headless rendering server
- Supports project file creation, inspection, and modification
- Provides audio rendering capabilities
- REST API for client interaction

## Setup
1. Clone the repository
2. Install dependencies with `npm install`
3. Start the server with `npm start`

## Tools
- `render-project`: Render an LMMS project file to audio
- `inspect-project`: Inspect the contents of an LMMS project file
- `modify-project`: Modify an LMMS project file

## Usage
```bash
npm start
# Then use the API endpoints to interact with LMMS
```