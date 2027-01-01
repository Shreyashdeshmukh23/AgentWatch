#!/usr/bin/env python3
"""Run the AgentWatch API server.

Usage:
    AGENTWATCH_API_KEY_REQUIRED=true \
    AGENTWATCH_API_KEYS="key1,key2,key3" \
    python scripts/run_api.py --port 8000 --host 0.0.0.0
"""

import argparse
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgentWatch API Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    args = parser.parse_args()

    import uvicorn
    from agentwatch import api

    uvicorn.run(
        "agentwatch.api:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )