const fs = require('fs');
const path = require('path');
const { createMcpServer, StdioServerTransport } = require('@modelcontextprotocol/sdk/dist/index.js');

// Create a minimal LMMS .mmp project file
function createProject(filePath) {
  const projectContent = `<?xml version="1.0"?>
<!DOCTYPE lmms-project>
<LMMS-Project creator="LMMS" version="1.0" type="song" creatorversion="1.2.0">
  <head timesig_numerator="4" bpm="130" timesig_denominator="4" mastervol="102" masterpitch="0"/>
  <song>
    <trackcontainer maximized="0" height="212" visible="1" minimized="0" x="5" y="5" type="song" width="600">
      <track muted="0" name="Drum" solo="0" type="1">
        <bbtrack>
          <trackcontainer maximized="0" height="150" visible="1" minimized="0" x="3" y="217" type="bbtrackcontainer" width="504">
            <track muted="0" name="Kick 01" solo="0" type="0">
              <instrumenttrack pitch="0" fxch="1" basenote="57" usemasterpitch="1" pitchrange="1" vol="76" pan="0">
                <instrument name="audiofileprocessor">
                  <audiofileprocessor stutter="0" interp="1" reversed="0" looped="0" sframe="0" lframe="0" src="/path/to/kick.ogg" eframe="1" amp="100"/>
                </instrument>
                <eldata ftype="0" fres="0.5" fcut="14000" fwet="0">
                  <elvol latt="0" dec="0.5" lamt="0" lspd_numerator="4" att="0" sustain="0.5" amt="0" userwavefile="" ctlenvamt="0" lshp="0" lspd_denominator="4" x100="0" lpdel="0" lspd="0.1" pdel="0" hold="0.5" syncmode="0" rel="0.1">
                  </elvol>
                  <elcut latt="0" dec="0.5" lamt="0" lspd_numerator="4" att="0" sustain="0.5" amt="0" userwavefile="" ctlenvamt="0" lshp="0" lspd_denominator="4" x100="0" lpdel="0" lspd="0.1" pdel="0" hold="0.5" syncmode="0" rel="0.1">
                  </elcut>
                  <elres latt="0" dec="0.5" lamt="0" lspd_numerator="4" att="0" sustain="0.5" amt="0" userwavefile="" ctlenvamt="#88888888888888888888888888888888"
                  </elres>
                </eldata>
                <chordcreator chord="#44444444444444444444444444444444"
              </instrumenttrack>
            </track>
          </trackcontainer>
        </bbtrack>
      </track>
    </trackcontainer>
  </song>
</LMMS-Project>`;

  // Write the project file
  fs.writeFileSync(filePath, projectContent);
  console.log(`Created project file at ${filePath}`);
}

// MCP server setup
const server = createMcpServer();
const transport = new StdioServerTransport();
server.addTransport(transport);

// Register the create_project tool
server.registerTool('create_project', (context, args) => {
  const filePath = path.join(process.cwd(), 'project.mmp');
  createProject(filePath);
  return {
    result: {
      status: 'success',
      message: `Project created at ${filePath}`
    }
  };
});

// Start the server
transport.start();
console.log('MCP server started');

// Example usage: create a project when the server starts
server.registerTool('create_project', (context, args) => {
  const filePath = path.join(process.cwd(), 'project.mmp');
  createProject(filePath);
  return {
    result: {
      status: 'success',
      message: `Project created at ${filePath}`
    }
  };
});

// Register the project_info tool
server.registerTool('project_info', (context, args) => {
  const filePath = args.filePath;
  const fs = require('fs');
  const path = require('path');
  const xml2js = require('xml2js');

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