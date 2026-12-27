const fs = require('fs');
const path = require('path');
const { createMcpServer, StdioServerTransport } = require('@modelcontextprotocol/sdk/dist/index.js');
const xml2js = require('xml2js');

// MCP server setup
const server = createMcpServer();
const transport = new StdioServerTransport();
server.addTransport(transport);

// Register the project_info tool
server.registerTool('project_info', (context, args) => {
  const filePath = args.filePath;
  
  // Parse the XML file
  const parser = new xml2js.Parser();
  const xml = fs.readFileSync(filePath, 'utf-8');
  parser.parseString(xml, (err, result) => {
    if (err) {
      return {
        result: {
          status: 'error',
          message: `Error parsing XML file: ${err.message}`
        }
      };
    }

    // Extract track information
    const tracks = [];
    const trackContainers = result['lmms-project']['song']['trackcontainer'];
    for (const container of trackContainers) {
      const tracksInContainer = container['track'];
      for (const track of tracksInContainer) {
        tracks.push({
          name: track.$.name,
          type: track.$.type,
          muted: track.$.muted === '1',
          solo: track.$.solo === '1'
        });
      }
    }

    return {
      result: {
        status: 'success',
        message: `Parsed ${tracks.length} tracks`,
        tracks: tracks
      }
    };
  });
});

// Start the server
transport.start();
console.log('MCP server started');