# src/tools/openapi_tools.py

import asyncio
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

# Nager.Date OpenAPI Spec (for relocation agent)
NAGER_DATE_OPENAPI_SPEC = {
    "openapi": "3.0.1",
    "info": {
        "title": "Nager.Date Public Holiday API",
        "version": "v3",
        "description": "Holiday API used for relocation insights.",
    },
    "servers": [{"url": "https://date.nager.at"}],
    "paths": {
        "/api/v3/PublicHolidays/{year}/{countryCode}": {
            "get": {
                "operationId": "public_holidays_v3",
                "summary": "Get public holidays for a given year & country.",
                "parameters": [
                    {
                        "name": "year",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "integer"},
                    },
                    {
                        "name": "countryCode",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    },
                ],
                "responses": {
                    "200": {
                        "description": "List of public holidays.",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "date": {"type": "string"},
                                            "localName": {"type": "string"},
                                            "name": {"type": "string"},
                                            "countryCode": {"type": "string"},
                                            "fixed": {"type": "boolean"},
                                            "global": {"type": "boolean"},
                                            "counties": {
                                                "type": "array",
                                                "items": {"type": "string"},
                                            },
                                            "launchYear": {
                                                "type": "integer",
                                                "nullable": True,
                                            },
                                            "types": {
                                                "type": "array",
                                                "items": {"type": "string"},
                                            },
                                        },
                                        "required": [
                                            "date",
                                            "localName",
                                            "name",
                                            "countryCode",
                                        ],
                                    },
                                },
                            }
                        },
                    }
                },
            }
        },
        "/api/v3/NextPublicHolidaysWorldwide": {
            "get": {
                "operationId": "next_public_holidays_worldwide_v3",
                "summary": "Worldwide upcoming public holidays.",
                "responses": {
                    "200": {
                        "description": "Array of upcoming holidays.",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "array",
                                    "items": {"type": "object"},
                                }
                            }
                        },
                    }
                },
            }
        },
        "/api/v3/Version": {
            "get": {
                "operationId": "get_version_v3",
                "summary": "Get API version.",
                "responses": {
                    "200": {
                        "description": "Returns a version string.",
                        "content": {
                            "application/json": {
                                "schema": {"type": "string"}
                            }
                        },
                    }
                },
            }
        },
    },
}

_toolset = OpenAPIToolset(spec_dict=NAGER_DATE_OPENAPI_SPEC)


async def _load_tools_async():
    return await _toolset.get_tools()


try:
    NAGER_DATE_TOOLS = asyncio.get_event_loop().run_until_complete(
        _load_tools_async()
    )
except RuntimeError:
    loop = asyncio.new_event_loop()
    NAGER_DATE_TOOLS = loop.run_until_complete(_load_tools_async())
