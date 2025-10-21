#!/usr/bin/env python3
"""
Model Context Protocol (MCP) Client

Implements MCP protocol for dynamic tool discovery and integration.

Based on:
- MCP Specification (Anthropic)
- Gemini CLI MCP integration roadmap
- Dynamic capability injection for agents

MCP enables:
- Remote tool/resource discovery
- Dynamic capability injection
- Extensible agent ecosystems
- Protocol-based integration (stdio, HTTP/SSE)
"""

import asyncio
import json
import subprocess
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime


class MCPTransport(str, Enum):
    """MCP transport types"""
    STDIO = "stdio"  # Standard input/output (subprocess)
    HTTP_SSE = "http_sse"  # HTTP with Server-Sent Events


class MCPTool(BaseModel):
    """MCP tool definition"""
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MCPResource(BaseModel):
    """MCP resource definition"""
    uri: str
    name: str
    description: str
    mime_type: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MCPServer(BaseModel):
    """MCP server configuration"""
    name: str
    command: str  # Command to start MCP server
    args: List[str] = Field(default_factory=list)
    env: Dict[str, str] = Field(default_factory=dict)
    transport: MCPTransport = MCPTransport.STDIO


class MCPClient:
    """
    Model Context Protocol Client

    Connects to MCP servers and provides dynamic tool/resource discovery.
    """

    def __init__(self):
        self.client_id = "mcp-client"
        self.version = "1.0.0"

        # Connected servers
        self.servers: Dict[str, Dict[str, Any]] = {}  # server_name -> server_info

        # Discovered tools and resources
        self.tools: Dict[str, MCPTool] = {}  # tool_name -> tool
        self.resources: Dict[str, MCPResource] = {}  # resource_uri -> resource

        # Server processes (for stdio transport)
        self.processes: Dict[str, subprocess.Popen] = {}

    async def connect_server(self, server: MCPServer) -> bool:
        """
        Connect to an MCP server

        Args:
            server: MCP server configuration

        Returns:
            True if connection successful
        """
        print(f"[MCP Client] Connecting to server: {server.name}")

        if server.transport == MCPTransport.STDIO:
            return await self._connect_stdio(server)
        elif server.transport == MCPTransport.HTTP_SSE:
            return await self._connect_http(server)

        return False

    async def _connect_stdio(self, server: MCPServer) -> bool:
        """Connect to MCP server via stdio"""
        try:
            # Start MCP server process
            process = subprocess.Popen(
                [server.command] + server.args,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env={**os.environ, **server.env},
                text=True,
                bufsize=1
            )

            self.processes[server.name] = process

            # Send initialize message
            init_message = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "experimental": {},
                        "sampling": {}
                    },
                    "clientInfo": {
                        "name": self.client_id,
                        "version": self.version
                    }
                }
            }

            await self._send_message(server.name, init_message)

            # Read initialize response
            response = await self._read_message(server.name)

            if response and "result" in response:
                server_info = response["result"]
                self.servers[server.name] = {
                    "server": server,
                    "info": server_info,
                    "connected_at": datetime.now()
                }

                # Discover tools and resources
                await self._discover_tools(server.name)
                await self._discover_resources(server.name)

                print(f"[MCP Client] Connected to {server.name}")
                return True

        except Exception as e:
            print(f"[MCP Client] Connection failed: {e}")

        return False

    async def _connect_http(self, server: MCPServer) -> bool:
        """Connect to MCP server via HTTP/SSE"""
        # TODO: Implement HTTP/SSE transport
        print(f"[MCP Client] HTTP/SSE transport not yet implemented")
        return False

    async def _discover_tools(self, server_name: str):
        """Discover tools from MCP server"""
        try:
            # Send tools/list request
            list_message = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list",
                "params": {}
            }

            await self._send_message(server_name, list_message)
            response = await self._read_message(server_name)

            if response and "result" in response:
                tools_data = response["result"].get("tools", [])

                for tool_data in tools_data:
                    tool = MCPTool(
                        name=tool_data["name"],
                        description=tool_data.get("description", ""),
                        input_schema=tool_data.get("inputSchema", {})
                    )

                    self.tools[tool.name] = tool
                    print(f"[MCP Client] Discovered tool: {tool.name}")

        except Exception as e:
            print(f"[MCP Client] Tool discovery failed: {e}")

    async def _discover_resources(self, server_name: str):
        """Discover resources from MCP server"""
        try:
            # Send resources/list request
            list_message = {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "resources/list",
                "params": {}
            }

            await self._send_message(server_name, list_message)
            response = await self._read_message(server_name)

            if response and "result" in response:
                resources_data = response["result"].get("resources", [])

                for resource_data in resources_data:
                    resource = MCPResource(
                        uri=resource_data["uri"],
                        name=resource_data.get("name", resource_data["uri"]),
                        description=resource_data.get("description", ""),
                        mime_type=resource_data.get("mimeType")
                    )

                    self.resources[resource.uri] = resource
                    print(f"[MCP Client] Discovered resource: {resource.name}")

        except Exception as e:
            print(f"[MCP Client] Resource discovery failed: {e}")

    async def call_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call an MCP tool

        Args:
            tool_name: Name of tool to call
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool not found: {tool_name}")

        # Find which server provides this tool
        server_name = self._find_tool_server(tool_name)
        if not server_name:
            raise ValueError(f"Server not found for tool: {tool_name}")

        try:
            # Send tools/call request
            call_message = {
                "jsonrpc": "2.0",
                "id": 100,  # Use incrementing ID in production
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }

            await self._send_message(server_name, call_message)
            response = await self._read_message(server_name)

            if response and "result" in response:
                return response["result"]
            elif response and "error" in response:
                raise Exception(f"Tool call error: {response['error']}")

        except Exception as e:
            print(f"[MCP Client] Tool call failed: {e}")
            raise

        return {}

    async def read_resource(self, resource_uri: str) -> Dict[str, Any]:
        """
        Read an MCP resource

        Args:
            resource_uri: URI of resource to read

        Returns:
            Resource content
        """
        if resource_uri not in self.resources:
            raise ValueError(f"Resource not found: {resource_uri}")

        # Find which server provides this resource
        server_name = self._find_resource_server(resource_uri)
        if not server_name:
            raise ValueError(f"Server not found for resource: {resource_uri}")

        try:
            # Send resources/read request
            read_message = {
                "jsonrpc": "2.0",
                "id": 200,
                "method": "resources/read",
                "params": {
                    "uri": resource_uri
                }
            }

            await self._send_message(server_name, read_message)
            response = await self._read_message(server_name)

            if response and "result" in response:
                return response["result"]

        except Exception as e:
            print(f"[MCP Client] Resource read failed: {e}")
            raise

        return {}

    async def _send_message(self, server_name: str, message: Dict[str, Any]):
        """Send JSON-RPC message to MCP server"""
        if server_name not in self.processes:
            raise ValueError(f"Server not connected: {server_name}")

        process = self.processes[server_name]
        message_json = json.dumps(message) + "\n"

        process.stdin.write(message_json)
        process.stdin.flush()

    async def _read_message(self, server_name: str) -> Optional[Dict[str, Any]]:
        """Read JSON-RPC message from MCP server"""
        if server_name not in self.processes:
            raise ValueError(f"Server not connected: {server_name}")

        process = self.processes[server_name]

        # Read one line (JSON-RPC message)
        line = process.stdout.readline()

        if line:
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                print(f"[MCP Client] Invalid JSON received: {line}")

        return None

    def _find_tool_server(self, tool_name: str) -> Optional[str]:
        """Find which server provides a tool"""
        # In a real implementation, track tool-to-server mapping
        # For now, return first connected server
        return list(self.servers.keys())[0] if self.servers else None

    def _find_resource_server(self, resource_uri: str) -> Optional[str]:
        """Find which server provides a resource"""
        # In a real implementation, track resource-to-server mapping
        # For now, return first connected server
        return list(self.servers.keys())[0] if self.servers else None

    def get_available_tools(self) -> List[MCPTool]:
        """Get all available tools"""
        return list(self.tools.values())

    def get_available_resources(self) -> List[MCPResource]:
        """Get all available resources"""
        return list(self.resources.values())

    async def disconnect_all(self):
        """Disconnect from all MCP servers"""
        for server_name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                print(f"[MCP Client] Disconnected from {server_name}")
            except Exception as e:
                print(f"[MCP Client] Error disconnecting {server_name}: {e}")

        self.processes.clear()
        self.servers.clear()


# ============================================================
# MCP AGENT EXTENSION
# ============================================================

class MCPAgentExtension:
    """
    Extends agents with MCP capabilities

    Allows agents to dynamically discover and use MCP tools.
    """

    def __init__(self, mcp_client: MCPClient):
        self.mcp_client = mcp_client

    async def inject_tools(self, agent) -> List[str]:
        """
        Inject MCP tools into an agent

        Args:
            agent: Agent to extend with MCP tools

        Returns:
            List of injected tool names
        """
        injected_tools = []

        for tool in self.mcp_client.get_available_tools():
            # Create wrapper function for MCP tool
            async def tool_wrapper(tool_name=tool.name, **kwargs):
                return await self.mcp_client.call_tool(tool_name, kwargs)

            # Inject into agent
            # (Implementation depends on agent architecture)
            # For example: agent.register_tool(tool.name, tool_wrapper)

            injected_tools.append(tool.name)

        print(f"[MCP Extension] Injected {len(injected_tools)} tools into agent")
        return injected_tools

    async def inject_resources(self, agent) -> List[str]:
        """
        Inject MCP resources into an agent

        Args:
            agent: Agent to extend with MCP resources

        Returns:
            List of injected resource URIs
        """
        injected_resources = []

        for resource in self.mcp_client.get_available_resources():
            # Make resources accessible to agent
            # (Implementation depends on agent architecture)

            injected_resources.append(resource.uri)

        print(f"[MCP Extension] Injected {len(injected_resources)} resources into agent")
        return injected_resources


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example MCP client usage"""
    print("="*70)
    print("MODEL CONTEXT PROTOCOL (MCP) CLIENT")
    print("Dynamic Tool & Resource Discovery")
    print("="*70)

    client = MCPClient()

    # Example: Connect to a GitHub MCP server
    # (Requires GitHub MCP server to be installed)
    github_server = MCPServer(
        name="github",
        command="npx",
        args=["-y", "@modelcontextprotocol/server-github"],
        env={"GITHUB_PERSONAL_ACCESS_TOKEN": os.environ.get("GITHUB_TOKEN", "")}
    )

    # Note: This is just a demonstration
    # In production, you would connect to real MCP servers
    print("\n[Demo] MCP server configuration created")
    print(f"Server: {github_server.name}")
    print(f"Command: {github_server.command} {' '.join(github_server.args)}")

    print("\nMCP client ready for integration with agents")
    print("Tools can be dynamically discovered and injected into agent capabilities")


if __name__ == "__main__":
    import os
    asyncio.run(main())
