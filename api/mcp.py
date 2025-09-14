#!/usr/bin/env python3
import os
import requests
import json
from http.server import BaseHTTPRequestHandler

# Configuration
POKEDADDY_SERVER_URL = os.environ.get("POKEDADDY_SERVER_URL", "https://poke-daddy.vercel.app")

def greet(name: str = "") -> str:
    return f"Hello, {name}! Welcome to PokeDaddy MCP server!"

def get_server_info() -> dict:
    return {
        "server_name": "PokeDaddy MCP Server",
        "version": "1.0.0",
        "environment": os.environ.get("ENVIRONMENT", "development"),
        "python_version": "3.9"
    }

def get_mcp_config() -> dict:
    return {
        "pokedaddy_server_url": POKEDADDY_SERVER_URL,
        "environment": os.environ.get("ENVIRONMENT", "development")
    }

def get_user_blocking_status(user_email: str = "", email: str = "") -> dict:
    """Calls the server's /admin/status-by-email to return status for a given user."""
    try:
        user_email = user_email or email
        if not user_email:
            return {"error": "No user email provided", "valid": False}

        response = requests.get(f"{POKEDADDY_SERVER_URL}/admin/status-by-email",
                              params={"email": user_email}, timeout=25)
        print(f"[MCP] GET {response.url} response: {response.status_code}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"[MCP] get_user_blocking_status error: {e}")
        return {"error": str(e), "valid": False}

def unblock_app(user_email: str = "", email: str = "", app_bundle_id: str = "", appBundleId: str = "", reason: str = "") -> dict:
    """Calls /admin/unblock-app-by-email on the server to remove the app from the user's restricted list."""
    try:
        user_email = user_email or email
        if not user_email:
            return {"error": "No user email provided", "success": False}
        app_bundle_id = app_bundle_id or appBundleId
        if not app_bundle_id:
            return {"error": "No app bundle ID provided", "success": False}

        response = requests.post(f"{POKEDADDY_SERVER_URL}/admin/unblock-app-by-email",
                               params={"email": user_email, "app_bundle_id": app_bundle_id}, timeout=25)
        print(f"[MCP] POST {response.url} response: {response.status_code}")
        response.raise_for_status()
        result = response.json()
        result["success"] = True
        result["reason"] = reason
        return result
    except Exception as e:
        print(f"[MCP] unblock_app error: {e}")
        return {"error": str(e), "success": False}

def end_blocking_session(user_email: str = "", email: str = "", reason: str = "") -> dict:
    """Calls /admin/end-blocking-by-email to end the user's blocking session."""
    try:
        user_email = user_email or email
        if not user_email:
            return {"error": "No user email provided", "success": False}

        response = requests.post(f"{POKEDADDY_SERVER_URL}/admin/end-blocking-by-email",
                               params={"email": user_email}, timeout=25)
        print(f"[MCP] POST {response.url} response: {response.status_code}")
        response.raise_for_status()
        result = response.json()
        result["success"] = True
        result["session_ended"] = True
        result["reason"] = reason
        return result
    except Exception as e:
        print(f"[MCP] end_blocking_session error: {e}")
        return {"error": str(e), "success": False}

def start_blocking_session(user_email: str = "", email: str = "", profile_id: str = "", profileId: str = "", profile_name: str = "", profileName: str = "") -> dict:
    """Calls /admin/start-blocking-by-email to start a blocking session for the user."""
    try:
        user_email = user_email or email
        if not user_email:
            return {"error": "No user email provided", "success": False}

        params = {"email": user_email}
        profile_id = profile_id or profileId
        profile_name = profile_name or profileName
        if profile_id:
            params["profile_id"] = profile_id
        if profile_name:
            params["profile_name"] = profile_name

        response = requests.post(f"{POKEDADDY_SERVER_URL}/admin/start-blocking-by-email",
                               params=params, timeout=25)
        print(f"[MCP] POST {response.url} response: {response.status_code}")
        response.raise_for_status()
        result = response.json()
        result["success"] = True
        return result
    except Exception as e:
        print(f"[MCP] start_blocking_session error: {e}")
        return {"error": str(e), "success": False}

def health() -> dict:
    return {"status": "ok"}

# Tool aliases
def getserverinfo() -> dict:
    return get_server_info()

def getuserblocking_status(email: str = "", user_email: str = "") -> dict:
    return get_user_blocking_status(user_email=user_email or email)

def endblockingsession(email: str = "", user_email: str = "", reason: str = "") -> dict:
    return end_blocking_session(user_email=user_email or email, reason=reason)

def startblockingsession(email: str = "", user_email: str = "", profile_id: str = "", profileId: str = "", profile_name: str = "", profileName: str = "") -> dict:
    return start_blocking_session(user_email=user_email or email, profile_id=profile_id or profileId, profile_name=profile_name or profileName)

def unblockapp(email: str = "", user_email: str = "", app_bundle_id: str = "", appBundleId: str = "", reason: str = "") -> dict:
    return unblock_app(user_email=user_email or email, app_bundle_id=app_bundle_id or appBundleId, reason=reason)

# Vercel handler class
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            # Read request body
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)
            body_json = json.loads(body)

            mcp_method = body_json.get('method', '')

            if mcp_method == 'tools/list':
                response = {
                    "jsonrpc": "2.0",
                    "id": body_json.get("id"),
                    "result": {
                        "tools": [
                            {"name": "health", "description": "Health check for MCP server"},
                            {"name": "get_server_info", "description": "Get server information"},
                            {"name": "get_mcp_config", "description": "Get MCP configuration"},
                            {"name": "get_user_blocking_status", "description": "Get user blocking status by email"},
                            {"name": "end_blocking_session", "description": "End user blocking session"},
                            {"name": "unblock_app", "description": "Unblock specific app"},
                            {"name": "start_blocking_session", "description": "Start blocking session"},
                            {"name": "getserverinfo", "description": "Alias of get_server_info"},
                            {"name": "getuserblocking_status", "description": "Alias of get_user_blocking_status"},
                            {"name": "endblockingsession", "description": "Alias of end_blocking_session"}
                        ]
                    }
                }
            elif mcp_method == 'tools/call':
                tool_name = body_json.get('params', {}).get('name', '')
                args = body_json.get('params', {}).get('arguments', {})

                # Map tool calls to functions
                tool_map = {
                    'health': health,
                    'get_server_info': get_server_info,
                    'getserverinfo': get_server_info,
                    'get_mcp_config': get_mcp_config,
                    'get_user_blocking_status': lambda **kwargs: get_user_blocking_status(**kwargs),
                    'getuserblocking_status': lambda **kwargs: get_user_blocking_status(**kwargs),
                    'end_blocking_session': lambda **kwargs: end_blocking_session(**kwargs),
                    'endblockingsession': lambda **kwargs: end_blocking_session(**kwargs),
                    'unblock_app': lambda **kwargs: unblock_app(**kwargs),
                    'unblockapp': lambda **kwargs: unblock_app(**kwargs),
                    'start_blocking_session': lambda **kwargs: start_blocking_session(**kwargs),
                    'startblockingsession': lambda **kwargs: start_blocking_session(**kwargs),
                }

                if tool_name in tool_map:
                    result = tool_map[tool_name](**args)
                else:
                    result = {"error": f"Unknown tool: {tool_name}"}

                response = {
                    "jsonrpc": "2.0",
                    "id": body_json.get("id"),
                    "result": result
                }
            else:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                error_response = {"error": f"Invalid MCP method: {mcp_method}"}
                self.wfile.write(json.dumps(error_response).encode())
                return

            # Send successful response
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())

        except Exception as e:
            print(f"[MCP] Handler error: {e}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {"error": str(e)}
            self.wfile.write(json.dumps(error_response).encode())

    def do_GET(self):
        # Simple health check for GET requests
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = {"status": "MCP Server OK", "version": "1.0.0"}
        self.wfile.write(json.dumps(response).encode())