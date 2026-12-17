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
"""Output models shared by Mimecast actions."""

from pydantic import ConfigDict
from soar_sdk.action_results import ActionOutput, OutputField, PermissiveActionOutput


class MimecastOutput(PermissiveActionOutput):
    """Pass through Mimecast response rows with redacted validation warnings."""

    model_config = ConfigDict(hide_input_in_errors=True)


class StatusSummary(ActionOutput):
    status: str


class MetaOutput(MimecastOutput):
    status: float = OutputField(cef_types=[], example_values=[200])


class RemovedUrlOutput(MimecastOutput):
    id: str = OutputField(cef_types=["mimecast url id"])


class PaginationOutput(MimecastOutput):
    next: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNodjskOgjAURf-lW1lYNELdiagxTBKGyBLbpykBazpoivHfJSxvTnLO_aJX-wDFR-AMbbGDFFAj54GazJZ5b7tPvApCWnrZZrCdv6zy5Hw8XMDkN5u4VS36gvAAk3vtRuoU--loIrJovCtyEDVKiwEkFQwm475IQ7zzyJpM7A1ScfGcqxKokEzpVur5x-8P9e4xgQ"  # pragma: allowlist secret
        ],
    )
    pageSize: float | None = OutputField(cef_types=[], example_values=[1])
    previous: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNodjc0KgkAYAN9lrwm5Jth2q6wof1BEsehi66dslhv7uUVG7555HAZmPuRR1ICiB1GSBTUIAtdqBBJRv07dJj80p1l7ntrNtcJXi2YaB_vtJgIdX96BlWbyljCxoqzKLA93_jzstccmRycnBuEaO3kHxWUJQ3KdhC5dOsxmg3uCQiHbcauAS1ViV6ju_za_PzBDMfk"  # pragma: allowlist secret
        ],
    )
    totalCount: float | None = OutputField(cef_types=[], example_values=[3])


class PaginatedMetaOutput(MimecastOutput):
    pagination: PaginationOutput | None
    status: float | None = OutputField(cef_types=[], example_values=[200])
