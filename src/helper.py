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
"""Shared Mimecast HTTP, OAuth, response, and pagination helpers."""

import re
import uuid
from ipaddress import ip_address

import httpx2
from pydantic import ValidationError
from soar_sdk.auth import OAuthConfig, SOARAssetOAuthClient
from soar_sdk.auth.client import (
    AuthorizationRequiredError,
    ConfigurationChangedError,
    OAuthClientError,
    TokenExpiredError,
)
from soar_sdk.exceptions import ActionFailure

from .consts import (
    DEFAULT_MAX_PAGES,
    DEFAULT_MAX_RESULTS,
    DEFAULT_TIMEOUT,
    MIMECAST_API_PATH_OAUTH_TOKEN,
    MIMECAST_ERR_INVALID_INT,
    MIMECAST_ERR_NEGATIVE_AND_ZERO_INT,
    MIMECAST_ERR_NEGATIVE_INT,
    MIMECAST_ERR_PAGINATION,
    MIMECAST_ERR_PROCESSING_RESPONSE,
)


def _get_access_token(asset, *, force_renew=False):
    config = OAuthConfig(
        client_id=asset.client_id,
        client_secret=asset.client_secret,
        token_endpoint=f"{asset.base_url.rstrip('/')}{MIMECAST_API_PATH_OAUTH_TOKEN}",
        grant_type="client_credentials",
    )
    try:
        with httpx2.Client(
            verify=asset.verify_server_cert, timeout=DEFAULT_TIMEOUT
        ) as client:
            oauth = SOARAssetOAuthClient(config, asset.auth_state, http_client=client)
            if not force_renew:
                try:
                    return oauth.get_valid_token(auto_refresh=False).access_token
                except (
                    AuthorizationRequiredError,
                    ConfigurationChangedError,
                    TokenExpiredError,
                ):
                    # Client-credential assets can request a new token without reauthorization.
                    pass
            return oauth.fetch_token_with_client_credentials().access_token
    except (OAuthClientError, ValidationError, httpx2.InvalidURL) as error:
        raise ActionFailure(
            "Could not authenticate with Mimecast. Check the asset credentials and API URL."
        ) from error


def _process_response(response):
    """Check HTTP and Mimecast function status before returning a JSON object."""
    status = response.status_code
    if not response.content and response.is_success:
        return {}
    if "json" not in response.headers.get("Content-Type", "").lower():
        raise ActionFailure(f"Expected a JSON response from Mimecast (HTTP {status}).")
    try:
        payload = response.json()
    except ValueError as error:
        raise ActionFailure(
            f"Mimecast returned invalid JSON (HTTP {status})."
        ) from error
    if not isinstance(payload, dict):
        raise ActionFailure(f"Expected a JSON object from Mimecast (HTTP {status}).")

    if payload.get("fail"):
        try:
            message = payload["fail"][0]["errors"][0]["message"]
        except (KeyError, IndexError, TypeError) as error:
            raise ActionFailure(
                f"Mimecast reported a failure (HTTP {status})."
            ) from error
        if isinstance(message, str) and message.strip():
            raise ActionFailure(
                f"Error from server. Message from server: {' '.join(message.split())[:512]}"
            )
        raise ActionFailure(f"Mimecast reported a failure (HTTP {status}).")

    meta = payload.get("meta")
    function_status = meta.get("status") if isinstance(meta, dict) else None
    if not response.is_success:
        raise ActionFailure(f"Mimecast request failed (HTTP {status}).")
    if isinstance(function_status, int) and function_status >= 400:
        raise ActionFailure(
            f"Mimecast request failed (function status {function_status})."
        )
    return payload


def request_mimecast(
    asset,
    method,
    endpoint,
    *,
    headers=None,
    timeout=DEFAULT_TIMEOUT,
    force_renew=False,
    **request_options,
):
    """Send an authenticated request and retry once if the bearer token is rejected."""
    token = _get_access_token(asset, force_renew=force_renew)
    headers = httpx2.Headers(headers)
    headers["Authorization"] = f"Bearer {token}"
    headers["x-request-id"] = str(uuid.uuid4())
    url = f"{asset.base_url.rstrip('/')}{endpoint}"
    try:
        with httpx2.Client(
            verify=asset.verify_server_cert, timeout=timeout, follow_redirects=False
        ) as client:
            response = client.request(method, url, headers=headers, **request_options)
            if response.status_code == 401:
                headers["Authorization"] = (
                    f"Bearer {_get_access_token(asset, force_renew=True)}"
                )
                response = client.request(
                    method, url, headers=headers, **request_options
                )
    except (httpx2.InvalidURL, httpx2.RequestError) as error:
        raise ActionFailure(
            f"Could not complete the Mimecast request ({type(error).__name__})."
        ) from error
    return response


def make_rest_call(asset, endpoint, *, data, force_renew=False):
    """POST a JSON request and validate the Mimecast response envelope."""
    response = request_mimecast(
        asset,
        "POST",
        endpoint,
        headers={"Content-Type": "application/json"},
        force_renew=force_renew,
        json=data,
    )
    return _process_response(response)


def response_rows(value):
    """Validate an API array of objects without requiring any rows."""
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE)
    return value


def parse_output(model, data):
    """Report unexpected response fields without exposing their values in errors."""
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE) from error


def first_response_row(response):
    """Extract the first row from an endpoint that should return one."""
    rows = response.get("data")
    if not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE)
    return rows[0]


def parse_write_response(model, response, *, first_row=False):
    """Parse an acknowledged write and tell callers to verify it if parsing fails."""
    try:
        data = first_response_row(response) if first_row else response
        return parse_output(model, data)
    except ActionFailure as error:
        raise ActionFailure(
            "Mimecast acknowledged the request, but the result could not be read. "
            "Check the remote state before retrying."
        ) from error


def next_page_token(response):
    """Read an optional continuation token without hiding malformed metadata."""
    meta = response.get("meta")
    if meta is None:
        return None
    if not isinstance(meta, dict):
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE)
    pagination = meta.get("pagination")
    if pagination is None:
        return None
    if not isinstance(pagination, dict):
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE)
    token = pagination.get("next")
    if token is not None and not isinstance(token, str):
        raise ActionFailure(MIMECAST_ERR_PROCESSING_RESPONSE)
    return token or None


def paginate(asset, endpoint, *, data, limit=None, data_key=None):
    """Accumulate actual result rows, preserving the response envelope."""
    page_size = (
        min(DEFAULT_MAX_RESULTS, limit) if limit is not None else DEFAULT_MAX_RESULTS
    )
    pagination = data["meta"]["pagination"]
    pagination["pageSize"] = page_size

    response = {}
    rows = []
    grouped = {}
    seen_tokens = set()
    for _ in range(DEFAULT_MAX_PAGES):
        page = make_rest_call(asset, endpoint, data=data)
        page_rows = response_rows(page.get("data"))
        if data_key is None:
            items = page_rows
        elif page_rows:
            page_group = page_rows[0]
            items = response_rows(page_group.get(data_key))
            grouped.update(
                {key: value for key, value in page_group.items() if key != data_key}
            )
        else:
            items = []
        rows.extend(items)
        response.update(page)

        next_token = next_page_token(page)
        if (limit is not None and len(rows) >= limit) or not next_token:
            rows = rows[:limit]
            if data_key is None:
                response["data"] = rows
            elif rows or grouped or page_rows:
                response["data"] = [{**grouped, data_key: rows}]
            else:
                response["data"] = []
            return response
        if next_token in seen_tokens:
            raise ActionFailure(MIMECAST_ERR_PAGINATION)
        seen_tokens.add(next_token)
        pagination["pageToken"] = next_token
    raise ActionFailure(MIMECAST_ERR_PAGINATION)


def validate_integer(value, key):
    """Validate a positive integer action parameter."""
    if value is None:
        return None
    try:
        parsed = int(value)
        if parsed != value:
            raise ValueError
    except (TypeError, ValueError, OverflowError) as error:
        raise ActionFailure(MIMECAST_ERR_INVALID_INT.format(key=key)) from error
    if parsed < 0:
        raise ActionFailure(MIMECAST_ERR_NEGATIVE_INT.format(key=key))
    if parsed == 0:
        raise ActionFailure(MIMECAST_ERR_NEGATIVE_AND_ZERO_INT.format(key=key))
    return parsed


def member_filter(member):
    """Select the email or domain field for a group membership request."""
    if len(member) <= 255:
        if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", member):
            return {"emailAddress": member}
        if re.fullmatch(r"[\w-]+(?:\.[\w-]+)*\.?", member):
            try:
                ip_address(member.rstrip("."))
            except ValueError:
                return {"domain": member}
    raise ActionFailure("Member must be an email address or a domain name.")
