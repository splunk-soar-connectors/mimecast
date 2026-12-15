# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import json
import re
from typing import ClassVar
from urllib.parse import unquote, urlsplit

import httpx2
from soar_sdk.action_results import MakeRequestOutput
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import MakeRequestParams, Param

from ..consts import DEFAULT_TIMEOUT
from ..helper import request_mimecast
from ..models import Asset


HTTP_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
PROTECTED_HEADERS = {
    "authorization",
    "connection",
    "content-length",
    "cookie",
    "host",
    "proxy-authorization",
    "transfer-encoding",
    "x-request-id",
}
HEADER_NAME = re.compile(r"[!#$%&'*+.^_`|~0-9a-zA-Z-]+")
INVALID_ENDPOINT = (
    "Provide a relative Mimecast API endpoint, such as /api/directory/find-groups."
)


class MimecastMakeRequestParams(MakeRequestParams):
    http_method: str = Param(
        description="HTTP method to send to Mimecast.", value_list=HTTP_METHODS
    )
    endpoint: str = Param(
        description="Relative Mimecast API endpoint, such as /api/directory/find-groups."
    )
    body: str | None = Param(
        description="Request body. JSON is expected unless a different Content-Type header is set."
    )
    timeout: int | None = Param(
        description="Request timeout in seconds. Defaults to 30 seconds."
    )
    # Certificate verification is controlled by the asset.
    verify_ssl: ClassVar[bool] = True


def _validate_base_url(value):
    try:
        base = httpx2.URL(value)
    except httpx2.InvalidURL as error:
        raise ActionFailure(
            "Configure a valid HTTPS Mimecast API URL on the asset."
        ) from error
    if (
        base.scheme != "https"
        or not base.host
        or base.userinfo
        or "?" in value
        or "#" in value
    ):
        raise ActionFailure("Configure a valid HTTPS Mimecast API URL on the asset.")


def _get_endpoint(value):
    value = value.strip()
    try:
        parts = urlsplit(value)
    except ValueError as error:
        raise ActionFailure(INVALID_ENDPOINT) from error
    path = unquote(parts.path)
    if (
        not path
        or parts.scheme
        or parts.netloc
        or value.startswith("//")
        or path.startswith("//")
        or "#" in value
        or "\\" in path
        or any(char.isspace() for char in value)
        or any(ord(char) < 32 or ord(char) == 127 for char in value + path)
        or any(segment in {".", ".."} for segment in path.split("/"))
    ):
        raise ActionFailure(INVALID_ENDPOINT)
    return "/" + parts.path.lstrip("/"), parts.query


def _load_json(value, field):
    try:
        return json.loads(value)
    except ValueError as error:
        raise ActionFailure(f"{field} must contain valid JSON.") from error


def _get_headers(value):
    headers = httpx2.Headers(
        {"Accept": "application/json", "Content-Type": "application/json"}
    )
    if not value:
        return headers
    custom = _load_json(value, "Headers")
    if not isinstance(custom, dict):
        raise ActionFailure(
            "Headers must be a JSON object of header names and string values."
        )
    for name, header_value in custom.items():
        if name.lower() in PROTECTED_HEADERS:
            raise ActionFailure(
                "Request authentication, routing, and framing headers are managed by the connector."
            )
        if (
            not HEADER_NAME.fullmatch(name)
            or not isinstance(header_value, str)
            or any(ord(char) < 32 or ord(char) >= 127 for char in header_value)
        ):
            raise ActionFailure(
                "Headers must contain valid header names and ASCII string values."
            )
        headers[name] = header_value
    return headers


def _get_query(endpoint_query, value):
    query = httpx2.QueryParams(endpoint_query).multi_items()
    if not value:
        return query
    value = value.strip()
    if value.startswith(("{", "[")):
        value = _load_json(value, "Query parameters")
        if not isinstance(value, dict):
            raise ActionFailure("Query parameters in JSON must be an object.")
    else:
        value = value.removeprefix("?")
    query.extend(httpx2.QueryParams(value).multi_items())
    return query


def make_request(params: MimecastMakeRequestParams, asset: Asset) -> MakeRequestOutput:
    """Make a request to a Mimecast API endpoint using the configured asset."""
    _validate_base_url(asset.base_url)
    endpoint, endpoint_query = _get_endpoint(params.endpoint)
    method = params.http_method.strip().upper()
    if method not in HTTP_METHODS:
        raise ActionFailure("Select a supported HTTP method.")
    timeout = DEFAULT_TIMEOUT if params.timeout is None else params.timeout
    if timeout <= 0:
        raise ActionFailure("Timeout must be greater than zero.")
    headers = _get_headers(params.headers)
    query = _get_query(endpoint_query, params.query_parameters)
    if params.body and "json" in headers["Content-Type"].lower():
        _load_json(params.body, "Request body")

    response = request_mimecast(
        asset,
        method,
        endpoint,
        headers=headers,
        params=query,
        content=params.body,
        timeout=timeout,
    )
    return MakeRequestOutput(
        status_code=response.status_code, response_body=response.text
    )
