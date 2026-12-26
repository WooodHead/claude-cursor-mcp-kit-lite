#!/usr/bin/env python3
"""
OpenAPI 3.0/3.1 JSON -> Read-Only Python FastMCP Server Generator (Lite Edition).

Usage:
  python3 openapi_to_mcp.py --input spec.json --output server.py \
      [--name my-api] [--base-url-env API_BASE_URL] [--auth-env API_TOKEN] \
      [--auth-header Authorization] [--auth-scheme Bearer] [--read-only]
"""

from __future__ import annotations

import argparse
import keyword
import json
import re
import sys
from pathlib import Path
from typing import Any

HTTP_METHODS = ("get",)  # Lite edition emits GET endpoints only


def sanitize_ident(raw: str, fallback: str = "tool") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]+", "_", raw).strip("_").lower()
    cleaned = re.sub(r"_+", "_", cleaned)
    if not cleaned:
        cleaned = fallback
    if cleaned[0].isdigit():
        cleaned = f"op_{cleaned}"
    if keyword.iskeyword(cleaned):
        cleaned = f"{cleaned}_op"
    return cleaned


def resolve_ref(spec: dict[str, Any], schema: Any, depth: int = 0) -> dict[str, Any]:
    if not isinstance(schema, dict) or depth > 6:
        return {}
    ref = schema.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/"):
        node: Any = spec
        for part in ref[2:].split("/"):
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                return {}
        return resolve_ref(spec, node, depth + 1)
    return schema


def json_type_to_py(schema: dict[str, Any]) -> str:
    t = schema.get("type")
    if isinstance(t, list):
        non_null = [x for x in t if x != "null"]
        base = json_type_to_py({"type": non_null[0]}) if non_null else "Any"
        return f"Optional[{base}]" if "null" in t else base
    mapping = {
        "string": "str",
        "integer": "int",
        "number": "float",
        "boolean": "bool",
        "array": "list[Any]",
        "object": "dict[str, Any]",
    }
    if t in mapping:
        return mapping[t]
    if "properties" in schema:
        return "dict[str, Any]"
    return "Any"


def collect_operations(
    spec: dict[str, Any],
    read_only: bool,
) -> list[dict[str, Any]]:
    paths = spec.get("paths") or {}
    ops: list[dict[str, Any]] = []
    used_names: set[str] = set()

    for path, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue
        shared_params = path_item.get("parameters") or []
        for method in HTTP_METHODS:
            if method not in path_item:
                continue
            if read_only and method != "get":
                continue
            op = path_item[method]
            if not isinstance(op, dict):
                continue

            raw_id = op.get("operationId") or f"{method}_{path}"
            func_name = sanitize_ident(str(raw_id))
            suffix = 2
            base_name = func_name
            while func_name in used_names:
                func_name = f"{base_name}_{suffix}"
                suffix += 1
            used_names.add(func_name)

            merged_params: list[dict[str, Any]] = []
            seen_p: set[tuple[str, str]] = set()
            for p_raw in [*shared_params, *(op.get("parameters") or [])]:
                p = resolve_ref(spec, p_raw)
                if not p or "name" not in p or "in" not in p:
                    continue
                if p["in"] not in ("path", "query", "header"):
                    continue
                key = (str(p["in"]), str(p["name"]))
                if key in seen_p:
                    continue
                seen_p.add(key)
                p_schema = resolve_ref(spec, p.get("schema") or {})
                merged_params.append(
                    {
                        "name": str(p["name"]),
                        "py_name": sanitize_ident(str(p["name"]), "param"),
                        "in": str(p["in"]),
                        "required": bool(p.get("required") or p["in"] == "path"),
                        "py_type": json_type_to_py(p_schema),
                        "description": str(p.get("description") or "").replace("\n", " ").strip(),
                    }
                )

            has_body = False
            body_required = False
            body_desc = ""
            rb = resolve_ref(spec, op.get("requestBody") or {})
            if rb and method in ("post", "put", "patch"):
                content = rb.get("content") or {}
                if "application/json" in content:
                    has_body = True
                    body_required = bool(rb.get("required"))
                    body_desc = str(rb.get("description") or "JSON request body").replace("\n", " ").strip()

            ops.append(
                {
                    "func_name": func_name,
                    "method": method.upper(),
                    "path": path,
                    "summary": str(op.get("summary") or op.get("description") or f"{method.upper()} {path}").replace("\n", " ").strip()[:220],
                    "params": merged_params,
                    "has_body": has_body,
                    "body_required": body_required,
                    "body_desc": body_desc,
                }
            )
    return ops


def render_python_server(
    spec: dict[str, Any],
    ops: list[dict[str, Any]],
    server_name: str,
    base_url_env: str,
    auth_env: str,
    auth_header: str,
    auth_scheme: str,
    read_only: bool,
) -> str:
    servers = spec.get("servers") or []
    default_url = ""
    if servers and isinstance(servers[0], dict):
        default_url = str(servers[0].get("url") or "")

    lines: list[str] = [
        '"""',
        f"Auto-generated FastMCP server for: {spec.get('info', {}).get('title', server_name)}",
        f"OpenAPI version: {spec.get('openapi', '3.0.0')} | Mode: {'read-only (GET)' if read_only else 'full'}",
        f"Generated tools: {len(ops)}",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "import os",
        "from typing import Any, Optional",
        "from urllib.parse import quote",
        "",
        "import httpx",
        "from mcp.server.fastmcp import FastMCP",
        "",
        f"BASE_URL = os.environ.get({base_url_env!r}, {default_url!r}).rstrip('/')",
        f"AUTH_ENV = {auth_env!r}",
        f"AUTH_HEADER = {auth_header!r}",
        f"AUTH_SCHEME = {auth_scheme!r}",
        "TIMEOUT_SECONDS = float(os.environ.get('MCP_HTTP_TIMEOUT', '20'))",
        "",
        f"mcp = FastMCP({server_name!r})",
        "",
        "",
        "def _auth_headers(extra: Optional[dict[str, str]] = None) -> dict[str, str]:",
        "    headers: dict[str, str] = {'Accept': 'application/json'}",
        "    token = os.environ.get(AUTH_ENV, '').strip()",
        "    if token:",
        "        headers[AUTH_HEADER] = f'{AUTH_SCHEME} {token}'.strip() if AUTH_SCHEME else token",
        "    if extra:",
        "        headers.update({k: str(v) for k, v in extra.items() if v is not None})",
        "    return headers",
        "",
        "",
        "async def _request(",
        "    method: str,",
        "    path: str,",
        "    *,",
        "    params: Optional[dict[str, Any]] = None,",
        "    json_body: Optional[dict[str, Any]] = None,",
        "    headers: Optional[dict[str, str]] = None,",
        ") -> Any:",
        "    if not BASE_URL:",
        f"        raise RuntimeError('Set {base_url_env} before calling API tools.')",
        "    clean_params = {k: v for k, v in (params or {}).items() if v is not None}",
        "    url = f'{BASE_URL}{path}'",
        "    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:",
        "        resp = await client.request(",
        "            method,",
        "            url,",
        "            params=clean_params or None,",
        "            json=json_body,",
        "            headers=_auth_headers(headers),",
        "        )",
        "        resp.raise_for_status()",
        "        content_type = resp.headers.get('content-type', '')",
        "        if 'json' in content_type:",
        "            return resp.json()",
        "        return {'status_code': resp.status_code, 'text': resp.text[:4000]}",
        "",
    ]

    for op in ops:
        req_args: list[str] = []
        opt_args: list[str] = []
        doc_lines: list[str] = [op["summary"]]
        path_expr = repr(op["path"])
        path_subs: list[tuple[str, str]] = []
        query_items: list[tuple[str, str]] = []
        header_items: list[tuple[str, str]] = []

        for p in op["params"]:
            arg_type = p["py_type"]
            if p["required"]:
                req_args.append(f"{p['py_name']}: {arg_type}")
            else:
                opt_type = arg_type if arg_type.startswith("Optional[") else f"Optional[{arg_type}]"
                opt_args.append(f"{p['py_name']}: {opt_type} = None")
            desc = p["description"] or f"{p['in']} parameter"
            doc_lines.append(f"  - {p['py_name']} ({p['in']}): {desc}")
            if p["in"] == "path":
                path_subs.append((p["name"], p["py_name"]))
            elif p["in"] == "query":
                query_items.append((p["name"], p["py_name"]))
            elif p["in"] == "header":
                header_items.append((p["name"], p["py_name"]))

        if op["has_body"]:
            if op["body_required"]:
                req_args.append("body: dict[str, Any]")
            else:
                opt_args.append("body: Optional[dict[str, Any]] = None")
            doc_lines.append(f"  - body (json): {op['body_desc']}")

        all_args = ", ".join([*req_args, *opt_args])
        doc_escaped = "\n".join(doc_lines).replace('"""', "'''")

        lines.append("")
        lines.append("@mcp.tool()")
        lines.append(f"async def {op['func_name']}({all_args}) -> Any:")
        lines.append(f'    """{doc_escaped}"""')
        if path_subs:
            lines.append(f"    path = {path_expr}")
            for raw_name, py_name in path_subs:
                lines.append(f"    path = path.replace('{{{raw_name}}}', quote(str({py_name}), safe=''))")
        else:
            lines.append(f"    path = {path_expr}")
        if query_items:
            q_literal = ", ".join(f"{rn!r}: {pn}" for rn, pn in query_items)
            lines.append(f"    params = {{{q_literal}}}")
        else:
            lines.append("    params = None")
        if header_items:
            h_literal = ", ".join(f"{rn!r}: {pn}" for rn, pn in header_items)
            lines.append(f"    extra_headers = {{{h_literal}}}")
        else:
            lines.append("    extra_headers = None")
        body_arg = "body" if op["has_body"] else "None"
        lines.append(
            f"    return await _request({op['method']!r}, path, params=params, json_body={body_arg}, headers=extra_headers)"
        )

    lines.extend(
        [
            "",
            "",
            "if __name__ == '__main__':",
            "    mcp.run()",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert OpenAPI 3.0/3.1 JSON into a typed Python FastMCP server.")
    parser.add_argument("--input", required=True, help="Path to OpenAPI 3.0/3.1 JSON file")
    parser.add_argument("--output", required=True, help="Output Python file path")
    parser.add_argument("--name", default="", help="MCP server display name")
    parser.add_argument("--base-url-env", default="API_BASE_URL", help="Env var holding the API base URL")
    parser.add_argument("--auth-env", default="API_TOKEN", help="Env var holding the API token or key")
    parser.add_argument("--auth-header", default="Authorization", help="HTTP header name for auth")
    parser.add_argument("--auth-scheme", default="Bearer", help="Prefix scheme (e.g. Bearer, or empty string for raw API keys)")
    parser.add_argument("--read-only", action="store_true", help="Emit GET endpoints only (safe least-privilege mode)")
    args = parser.parse_args(argv)

    spec_path = Path(args.input)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or "paths" not in spec:
        print("Error: input JSON must be an OpenAPI 3.0/3.1 object with a 'paths' field.", file=sys.stderr)
        return 1

    title = args.name or sanitize_ident(str(spec.get("info", {}).get("title") or "openapi-mcp"), "openapi-mcp")
    ops = collect_operations(spec, read_only=args.read_only)
    if not ops:
        print("Error: no matching operations found in OpenAPI spec.", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rendered = render_python_server(
        spec=spec,
        ops=ops,
        server_name=title,
        base_url_env=args.base_url_env,
        auth_env=args.auth_env,
        auth_header=args.auth_header,
        auth_scheme=args.auth_scheme,
        read_only=args.read_only,
    )
    out_path.write_text(rendered, encoding="utf-8")
    print(f"Generated {len(ops)} tool(s) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
